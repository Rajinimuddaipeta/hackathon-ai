<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>UPI Dispute Resolution Agent</title>

<style>
*{
  margin:0;
  padding:0;
  box-sizing:border-box;
  font-family:'Segoe UI', sans-serif;
}

body{
  background:#f4f6fb;
  display:flex;
  min-height:100vh;
}

/* SIDEBAR */
.sidebar{
  width:230px;
  background:#0097a7;
  color:white;
  padding:20px;
  display:flex;
  flex-direction:column;
  gap:12px;
}
.sidebar h2{margin-bottom:20px;}
.sidebar button{
  padding:14px;
  font-size:16px;
  font-weight:bold;
  border:none;
  border-radius:10px;
  background:rgba(255,255,255,0.15);
  color:white;
  cursor:pointer;
  text-align:left;
  transition:.3s;
}
.sidebar button:hover{
  background:white;
  color:#0097a7;
}

/* MAIN */
.main{
  flex:1;
  padding:20px;
  overflow:auto;
}

.page{
  display:none;
  background:white;
  padding:25px;
  border-radius:12px;
  box-shadow:0 4px 10px rgba(0,0,0,.08);
  opacity:0;
  transform:translateX(20px);
  transition:all .4s ease;
}
.page.show{
  display:block;
  opacity:1;
  transform:translateX(0);
}

/* AUTH */
.auth-box{
  max-width:400px;
  margin:80px auto;
  background:white;
  padding:25px;
  border-radius:12px;
  box-shadow:0 4px 10px rgba(0,0,0,.08);
}
input,select{
  width:100%;
  padding:10px;
  margin:8px 0 12px;
  border:1px solid #ddd;
  border-radius:8px;
}
button{
  padding:10px 16px;
  border:none;
  background:#0097a7;
  color:white;
  border-radius:8px;
  cursor:pointer;
}
.link{
  color:#0097a7;
  cursor:pointer;
  display:block;
  text-align:center;
  margin-top:10px;
}

/* LOGS */
.logs{
  margin-top:15px;
  background:#f9fafb;
  padding:12px;
  border-radius:10px;
  max-height:200px;
  overflow:auto;
}
.logs div{
  background:white;
  padding:8px;
  margin-bottom:6px;
  border-left:4px solid #0097a7;
  border-radius:6px;
}

/* TABLE */
table{
  width:100%;
  border-collapse:collapse;
}
th,td{
  padding:10px;
  border-bottom:1px solid #eee;
}
th{background:#f3f4f6;}

.badge{
  padding:5px 10px;
  border-radius:20px;
  font-size:12px;
}
.resolved{background:#d1fae5;color:#065f46;}
.pending{background:#fef3c7;color:#92400e;}

/* PROGRESS */
.progress{
  width:100%;
  height:12px;
  background:#eee;
  border-radius:10px;
  overflow:hidden;
  margin-top:10px;
}
.progress-bar{
  height:100%;
  width:0%;
  background:#00a3b5;
  transition:width .5s linear;
}
</style>
</head>

<body>

<!-- REGISTER -->
<div class="auth-box" id="registerPage">
  <h2>Register</h2>
  <input id="regUser" placeholder="Username">
  <input id="regPass" type="password" placeholder="Password">
  <input id="regMail" placeholder="Gmail">
  <input id="regPhone" placeholder="Phone">
  <button onclick="register()">Register</button>
  <span class="link" onclick="showLogin()">Already registered? Login</span>
</div>

<!-- LOGIN -->
<div class="auth-box" id="loginPage" style="display:none;">
  <h2>Login</h2>
  <input id="loginUser" placeholder="Username">
  <input id="loginPass" type="password" placeholder="Password">
  <button onclick="login()">Login</button>
  <span class="link" onclick="showRegister()">New user? Register</span>
</div>

<!-- APP -->
<div id="app" style="display:none;width:100%;">

  <div class="sidebar">
    <h2>💳 UPI Agent</h2>
    <button onclick="showPage('homePage')">🏠 Home</button>
    <button onclick="showPage('raisePage')">📝 Raise Complaint</button>
    <button onclick="showPage('dashboardPage')">📊 Dashboard</button>
    <button onclick="showPage('analyticsPage')">📈 Analytics</button>
    <button onclick="logout()">🚪 Logout</button>
  </div>

  <div class="main">

    <!-- HOME -->
    <div class="page show" id="homePage">
      <h1>Welcome to App 👋</h1>
      <div class="logs" id="homeLogs"></div>
    </div>

    <!-- RAISE COMPLAINT -->
    <div class="page" id="raisePage">
      <h2>Raise Complaint</h2>
      <div id="msgBox"></div>

      <input id="txn" placeholder="Transaction ID">
      <input id="cust" placeholder="Customer Name">
      <input id="upi" placeholder="UPI ID">

      <select id="reason">
        <option value="">Select Reason</option>
        <option>Transaction Failed</option>
        <option>Amount Not Credited</option>
        <option>Incorrect Debit</option>
      </select>

      <button onclick="processDispute()">Submit</button>

      <h3>Live Progress</h3>
      <div class="progress"><div class="progress-bar" id="progressBar"></div></div>

      <div class="logs" id="raiseLogs"></div>
    </div>

    <!-- DASHBOARD -->
    <div class="page" id="dashboardPage">
      <h2>Previous Transactions</h2>
      <table>
        <thead>
          <tr><th>ID</th><th>Transaction</th><th>Status</th></tr>
        </thead>
        <tbody id="history"></tbody>
      </table>
      <div class="logs" id="dashLogs"></div>
    </div>

    <!-- ANALYTICS -->
    <div class="page" id="analyticsPage">
      <h2>Analytics</h2>
      <p>Total: <b id="totalEl">0</b></p>
      <p>Resolved: <b id="refundEl">0</b></p>
      <p>Pending: <b id="pendingEl">0</b></p>
      <div class="logs" id="analyticsLogs"></div>
    </div>

  </div>
</div>

<script>
let currentUser = "",
    transactions = [];
let total = 0, refund = 0, pending = 0, count = 1;

/* SOUND */
function sound(ok){
  let ctx = new (window.AudioContext || window.webkitAudioContext)();
  let o = ctx.createOscillator();
  o.frequency.value = ok ? 700 : 200;
  o.connect(ctx.destination);
  o.start();
  setTimeout(()=>o.stop(),200);
}

/* LOGS */
function addLog(id,msg){
  let el = document.getElementById(id);
  el.innerHTML = "<div>"+msg+"</div>" + el.innerHTML;
}

/* AUTH */
function showLogin(){
  document.getElementById("registerPage").style.display = "none";
  document.getElementById("loginPage").style.display = "block";
}
function showRegister(){
  document.getElementById("loginPage").style.display = "none";
  document.getElementById("registerPage").style.display = "block";
}

function register(){
  const regUser = document.getElementById("regUser");
  const regPass = document.getElementById("regPass");
  const regMail = document.getElementById("regMail");
  const regPhone = document.getElementById("regPhone");

  if(!regUser.value || !regPass.value || !regMail.value || !regPhone.value){
    alert("Fill all fields");
    return;
  }
  localStorage.setItem("user_"+regUser.value,
    JSON.stringify({pass:regPass.value,transactions:[]})
  );
  alert("Registered");
  showLogin();
}

function login(){
  const loginUser = document.getElementById("loginUser");
  const loginPass = document.getElementById("loginPass");

  let d = localStorage.getItem("user_"+loginUser.value);
  if(!d){
    alert("User not found");
    return;
  }
  let obj = JSON.parse(d);
  if(obj.pass === loginPass.value){
    currentUser = loginUser.value;
    transactions = obj.transactions || [];
    document.getElementById("registerPage").style.display="none";
    document.getElementById("loginPage").style.display="none";
    document.getElementById("app").style.display="flex";
    loadDashboard();
    showPage("homePage");
    addLog("homeLogs","Welcome "+currentUser);
  } else {
    alert("Wrong password");
  }
}

function logout(){
  location.reload();
}

/* PAGE TRANSITION */
function showPage(id){
  document.querySelectorAll(".page").forEach(p=>p.classList.remove("show"));
  setTimeout(()=>document.getElementById(id).classList.add("show"),100);
}

/* SAVE */
function saveData(){
  let d = localStorage.getItem("user_"+currentUser);
  let obj = d ? JSON.parse(d) : {pass:"",transactions:[]};
  obj.transactions = transactions;
  localStorage.setItem("user_"+currentUser,JSON.stringify(obj));
}

/* LOAD DASHBOARD */
function loadDashboard(){
  const historyEl = document.getElementById("history");
  historyEl.innerHTML = "";
  transactions.forEach(t=>{
    let row = document.createElement("tr");
    row.innerHTML = `
      <td>${t.id}</td>
      <td>${t.txn}</td>
      <td>
        <span class="badge ${t.status=="Resolved"?"resolved":"pending"}">
          ${t.status}
        </span>
      </td>`;
    historyEl.appendChild(row);
  });
}

/* PROCESS */
function processDispute(){
  const txn = document.getElementById("txn");
  const cust = document.getElementById("cust");
  const upi = document.getElementById("upi");
  const reason = document.getElementById("reason");
  const msgBox = document.getElementById("msgBox");

  if(!txn.value || !cust.value || !upi.value || !reason.value){
    msgBox.innerHTML="<div style='color:red'>Fill all details</div>";
    sound(false);
    return;
  }

  msgBox.innerHTML="Processing...";
  let bar = document.getElementById("progressBar");
  bar.style.width="0%";

  let p = 0;
  let interval = setInterval(()=>{
    p += 20;
    bar.style.width = p + "%";
    if(p >= 100){
      clearInterval(interval);

      let result = Math.random() > 0.5 ? "Resolved" : "Pending";

      transactions.unshift({
        id:"DIS00"+count++,
        txn:txn.value,
        status:result
      });

      saveData();
      loadDashboard();

      if(result == "Resolved") refund++; else pending++;
      total++;

      document.getElementById("totalEl").innerText = total;
      document.getElementById("refundEl").innerText = refund;
      document.getElementById("pendingEl").innerText = pending;

      msgBox.innerHTML="<div style='color:green'>Complaint Submitted ✔</div>";
      sound(true);

      addLog("raiseLogs","Complaint added");
      addLog("dashLogs","New transaction saved");
      addLog("analyticsLogs","Status: "+result);
    }
  },600);
}
</script>

</body>
</html>