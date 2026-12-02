
let loadedAccount = sessionStorage.getItem("loadedAccount");



const mainBody = document.querySelector(".main-dash")
const loadingBody = document.querySelector(".loading-dash")
const loadingText = document.querySelector(".loading-text")

const loadName = document.querySelector("#name")
const loadEmail = document.querySelector("#email")
const loadRola = document.querySelector("#role")
const loadBalance = document.querySelector("#balance")



/* This can be even without onload because dash uses defer in script  */
async function loadUser() {
    try {
        const response = await fetch("/api/user/me")
        if (!response.ok) {
            window.location.replace("/index.html");
            return;
        }        
        
        const data = await response.json();


        mainBody.style.opacity = "1";
        mainBody.style.visibility = "visible";
        loadingBody.style.opacity = "0";
        loadingBody.style.visibility = "hidden";
        

        loadName.textContent += data.name 
        loadEmail.textContent += data.email 
        loadRola.textContent += data.role 

    }
    catch (error) {
        loadingText.textContent = "Something failed"
        console.error(error)
    }
}

loadUser();

/*
    sessionStorage.setItem("lastCard", i);
*/

const showScreen = document.querySelector(".show-screen")

async function loadAccounts() {
    try {
        const response = await fetch("/api/account/accounts");
        const data = await response.json();

        data.forEach((obj, i) => {
            const objDiv = document.createElement("div");
            
            objDiv.classList.add("account-div")
            if (i % 2 == 0) {
                objDiv.style.backgroundColor = "#e0dede";
            };

            Object.entries(obj).forEach(([key, value]) => {
                const objSpan = document.createElement("span");
                objSpan.textContent = `${key}: ${value}`;
                objDiv.appendChild(objSpan);
            });

            sessionStorage.setItem("loadedAccount", obj.account_id);

            showScreen.appendChild(objDiv);
        })
    }
    catch {
        console.error(error)
    }
};

const buttonShowAccounts = document.querySelector("#show-accounts")

buttonShowAccounts.addEventListener("click", () => {
    showScreen.replaceChildren(); 
    loadAccounts();
});




const buttonLogout = document.querySelector(".logout")

buttonLogout.addEventListener("click", () => {
    window.location.replace("/index.html");
});