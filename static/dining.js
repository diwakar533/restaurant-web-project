
const form = document.getElementById("reservation-form");
const message = document.getElementById("booking-message");
const submitButton = document.getElementById("booking-submit");
const dateInput = document.getElementById("date");
dateInput.min = new Date().toLocaleDateString("sv-SE", {timeZone:"Asia/Kolkata"});

const plan=document.querySelector("#plan");
const floor=document.querySelector("#floor");
const chosen=form.elements.table_id;
function selectTable(id){
  chosen.value=id;
  floor.querySelectorAll("button").forEach(b=>b.setAttribute("aria-pressed",String(b.dataset.id===String(id))));
  document.querySelector("#choice").textContent=id ? "Selected · T"+id : "Automatic · smallest suitable table in your chosen area";
}
function renderFloor(tables,area){
  floor.replaceChildren();
  for(const zone of [...new Set(tables.map(t=>t.zone))]){
    if(area && zone!==area)continue;
    const row=document.createElement("section");
    const title=document.createElement("h4");
    title.textContent=zone;
    row.append(title);
    for(const t of tables.filter(t=>t.zone===zone)){
      const b=document.createElement("button");
      b.type="button"; b.dataset.id=t.id; b.dataset.state=t.state;
      b.disabled=t.state!=="Available";
      b.setAttribute("aria-pressed","false");
      b.setAttribute("aria-label",zone+" T"+t.id+", "+t.capacity+" seats, "+t.state);
      b.innerHTML='<span class="tabletop">T'+t.id+'</span><small>'+t.capacity+' seats</small><small>'+t.state+'</small>';
      const top=b.querySelector(".tabletop");
      for(let i=0;i<t.capacity;i++){
        const chair=document.createElement("i");
        chair.style.transform="rotate("+(360*i/t.capacity)+"deg) translateY(-24px)";
        top.append(chair);
      }
      b.onclick=()=>selectTable(t.id);
      row.append(b);
    }
    floor.append(row);
  }
}
document.querySelector("#check").onclick=checkTables;
document.querySelector("#auto").onclick=()=>selectTable("");
const info = document.getElementById("availability");
let version = 0;
async function checkTables() {
  const current = ++version;
  selectTable("");
  plan.hidden=true;
  const {date, time, guests, area} = Object.fromEntries(new FormData(form));
  info.textContent = "Choose a date, time and party size to check availability · 90 min · IST";
  if (!date || !time || !guests) return;
  info.textContent = "Checking tables…";
  try {
    const response = await fetch("/api/availability?" + new URLSearchParams({date,time,guests,area}), {cache:"no-store"});
    const result = await response.json();
    if (current !== version) return;
    if(!response.ok) {info.textContent=result.error||"Please try again.";return;}
    const n = result.available;
    renderFloor(result.tables,area);
    plan.hidden=false;
    info.textContent = result.error || (n ? n + (n === 1 ? " table fits" : " tables fit") +
      " your party · 90 min · IST. We check again when you submit." : "No tables available. Try another date.");
    if (!n && result.alternatives?.length) {
      info.textContent = "Nearest openings · IST ";
      for (const t of result.alternatives) {
        const button = document.createElement("button");
        button.type = "button";
        button.className = "btn btn-dark";
        button.textContent = t;
        button.onclick = () => { form.elements.time.value=t; checkTables(); };
        info.append(button);
      }
    }
  } catch {
    if (current === version) info.textContent = "Could not check availability. Please try again.";
  }
}
for (const field of ["date","time","guests","area"]) form.elements[field].addEventListener("change", checkTables);
checkTables();
form.addEventListener("submit", async (event) => {
  event.preventDefault();
  message.className = "form-message";
  message.textContent = "";
  submitButton.disabled = true;
  submitButton.textContent = "Saving request...";
  const payload = Object.fromEntries(new FormData(form).entries());
  try {
    const response = await fetch("/api/reservations", {
      method: "POST",
      headers: {"Content-Type":"application/json", "Accept":"application/json"},
      body: JSON.stringify(payload)
    });
    const result = await response.json().catch(() => ({}));
    if (!response.ok) throw new Error(result.error || `Request failed (${response.status}).`);
    message.textContent = result.message || "Your reservation request was saved.";
    if (result.delivery==="failed") message.textContent += " Email failed. Your booking is saved.";
    const link=document.createElement("a");
    link.href=result.receipt;
    link.textContent="Open digital receipt ↗";
    link.target="_blank";
    link.rel="noopener";
    message.append(link);
    message.className = "form-message show success";
    form.reset();
    checkTables();
    document.getElementById("restaurant_name").value = "DineFlow";
    dateInput.min = new Date().toLocaleDateString("sv-SE", {timeZone:"Asia/Kolkata"});
  } catch (error) {
    checkTables();
    message.textContent = error instanceof TypeError
      ? "DineFlow could not reach the Flask server. Make sure `py app.py` is still running, then refresh this page."
      : (error.message || "Could not save your request. Please try again.");
    message.className = "form-message show error";
  } finally {
    submitButton.disabled = false;
    submitButton.textContent = "Send reservation request ↗";
  }
});

const category=document.querySelector("#category"), diet=document.querySelector("#diet");
function filterMenu(){
  let count=0;
  for(const section of document.querySelectorAll(".collection")){
    let matches=0;
    for(const plate of section.querySelectorAll(".plate")){
      plate.hidden=!!((category.value && section.dataset.category!==category.value) || (diet.value && plate.dataset.diet!==diet.value));
      if(!plate.hidden)matches++;
    }
    section.hidden=!matches;
    count+=matches;
  }
  document.querySelector("#total").textContent=count+(count===1?" dish":" dishes");
  document.querySelector("#empty").hidden=count!==0;
}
category.onchange=diet.onchange=filterMenu;
