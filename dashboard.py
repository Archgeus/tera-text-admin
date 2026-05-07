"""
dashboard.py — Embedded HTML for the TextAdmin web dashboard.
"""

HTML = r"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>TERA TextAdmin</title>
<style>
*{box-sizing:border-box;margin:0;padding:0}
body{font-family:Consolas,monospace;background:#1e1e2e;color:#cdd6f4;font-size:13px;padding:24px}
h1{font-size:18px;margin-bottom:20px;color:#89b4fa}
h2{font-size:13px;font-weight:600;margin-bottom:10px;color:#a6adc8}
.card{background:#181825;border-radius:6px;padding:16px;margin-bottom:20px}
.row{display:flex;gap:8px;align-items:center;flex-wrap:wrap}
textarea{width:100%;background:#11111b;color:#cdd6f4;border:1px solid #45475a;border-radius:4px;padding:8px;font:inherit;resize:vertical}
button{padding:8px 18px;border:none;border-radius:4px;cursor:pointer;font:inherit;font-weight:600}
.btn-send{background:#a6e3a1;color:#1e1e2e}
.btn-send:hover{background:#94e2d5}
.btn-send:disabled{opacity:.5;cursor:not-allowed}
.status{margin-top:8px;min-height:20px;font-size:12px}
.ok{color:#a6e3a1}.err{color:#f38ba8}
table{width:100%;border-collapse:collapse}
th{text-align:left;padding:4px 8px;border-bottom:1px solid #313244;color:#a6adc8;font-weight:normal}
td{padding:4px 8px;border-bottom:1px solid #181825;vertical-align:top}
tr:hover td{background:#181825}
.ts{color:#585b70;width:75px}
.res-ok{color:#a6e3a1}.res-fail{color:#f38ba8}
.dim{color:#585b70}
.conn{font-size:11px;margin-top:4px}
.conn.ok{color:#a6e3a1}.conn.err{color:#f38ba8}
</style>
</head>
<body>
<h1>&#x1F527; TERA TextAdmin</h1>

<div class="card">
  <h2>Send QA Command</h2>
  <p class="dim" style="margin-bottom:10px;font-size:12px">
    Sends a QA command to ArbiterServer. Returns only true/false via TCP.<br>
    All text output appears in the ArbiterServer console window, not here.<br>
    Connects to <span id="arbiter-addr">...</span> — requires <code>botIpMask="127.0.0.1/32"</code> in ServerConfig.xml.
  </p>
  <textarea id="msg" rows="3" placeholder="e.g. turn_netm on"></textarea>
  <div class="row" style="margin-top:8px">
    <button class="btn-send" id="btn-send" onclick="send()">Send Command</button>
    <span class="dim" style="font-size:11px">Ctrl+Enter</span>
  </div>
  <div class="status" id="status"></div>
</div>

<div class="card">
  <h2>Command History (this session)</h2>
  <table>
    <thead><tr><th class="ts">Time</th><th>Command</th><th style="width:60px">Result</th></tr></thead>
    <tbody id="history"></tbody>
  </table>
  <p class="dim" id="empty-msg" style="padding:8px;font-size:12px">No commands sent yet.</p>
</div>

<script>
function esc(s){return String(s).replace(/&/g,'&amp;').replace(/</g,'&lt;').replace(/>/g,'&gt;');}
function ts(t){return new Date(t*1000).toLocaleTimeString();}
const log=[];
document.getElementById("msg").addEventListener("keydown",e=>{
  if(e.ctrlKey&&e.key==="Enter"){e.preventDefault();send();}
});
async function send(){
  const msg=document.getElementById("msg").value.trim();
  if(!msg)return;
  const btn=document.getElementById("btn-send");
  btn.disabled=true;
  setStatus("Sending...","");
  try{
    const r=await fetch("/api/broadcast",{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify({message:msg})});
    const d=await r.json();
    if(r.ok){
      setStatus(d.message||"Sent OK","ok");
      document.getElementById("msg").value="";
    } else {
      setStatus(d.error||"Failed","err");
    }
    refreshHistory();
  } catch(e){
    setStatus("Request failed: "+e,"err");
  } finally {
    btn.disabled=false;
  }
}
function setStatus(txt,cls){
  const el=document.getElementById("status");
  el.className="status "+(cls||"dim");
  el.textContent=txt;
}
async function refreshHistory(){
  try{
    const r=await fetch("/api/history");
    const d=await r.json();
    const tbody=document.getElementById("history");
    const empty=document.getElementById("empty-msg");
    if(!d.history||!d.history.length){tbody.innerHTML="";empty.style.display="";return;}
    empty.style.display="none";
    tbody.innerHTML=d.history.map(e=>
      `<tr><td class="ts">${ts(e.ts)}</td><td>${esc(e.message)}</td>`+
      `<td class="${e.ok?'res-ok':'res-fail'}">${e.ok?'true':'false'}</td></tr>`
    ).join("");
    document.getElementById("arbiter-addr").textContent=d.arbiter||"?";
  }catch(e){}
}
refreshHistory();
setInterval(refreshHistory,5000);
</script>
</body>
</html>
"""
