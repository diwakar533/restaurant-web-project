const video = document.querySelector("#camera");
const hint = document.querySelector("#hint");
const canvas = document.createElement("canvas");
const ctx = canvas.getContext("2d", {willReadFrequently:true});
const start = document.querySelector("#start");
function stop() {
  video.srcObject?.getTracks().forEach(track => track.stop());
  video.srcObject = null;
  video.hidden = true;
  start.textContent = "Use camera";
}
function read(source,w,h) {
  if(!w || !h) return false;
  const scale = Math.min(1,1400/Math.max(w,h));
  canvas.width=w*scale; canvas.height=h*scale;
  ctx.drawImage(source,0,0,canvas.width,canvas.height);
  const pixels=ctx.getImageData(0,0,canvas.width,canvas.height);
  const result=jsQR(pixels.data,canvas.width,canvas.height);
  if(!result || !/^[a-f0-9]{32}$/.test(result.data)) return false;
  stop();
  document.querySelector("#code").value=result.data;
  document.querySelector("#verify").requestSubmit();
  return true;
}
function frame(){
  if(video.srcObject && !read(video,video.videoWidth,video.videoHeight)) setTimeout(frame,250);
}
start.onclick=async()=>{
  if(video.srcObject) return stop();
  try {
    video.srcObject=await navigator.mediaDevices.getUserMedia({video:{facingMode:"environment"}});
    video.hidden=false;
    start.textContent="Stop camera";
    await video.play();
    hint.textContent="Center the QR inside the camera view.";
    frame();
  } catch {
    stop();
    hint.textContent="Camera unavailable. Use HTTPS or localhost, allow camera access, or choose an image.";
  }
};
document.querySelector("#file").onchange=async e=>{
  stop();
  const file=e.target.files[0];
  if(!file) return;
  try{
    const bitmap=await createImageBitmap(file);
    if(!read(bitmap,bitmap.width,bitmap.height)) hint.textContent="No valid code found. Try a closer crop.";
    bitmap.close();
  }catch{hint.textContent="Choose a clear PNG or JPEG image.";}
  e.target.value="";
};
window.addEventListener("pagehide",stop);
