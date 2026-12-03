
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

loadUser().catch(err => console.error(err));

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
    loadAccounts().catch(err => console.error(err));
});


const buttonLogout = document.querySelector(".logout")

buttonLogout.addEventListener("click", () => {
    window.location.replace("/index.html");
});


const buttonCreateAccounts = document.querySelector("#create-account")

buttonCreateAccounts.addEventListener("click", () => {
    showScreen.replaceChildren();

    const divContainer = document.createElement("div");

    /* Account type select */
    const accountTypes = ["Personal", "Business", "Savings"];

    const accountTypeSelect = document.createElement("select");
    accountTypeSelect.classList.add("select-input");
    accountTypeSelect.name = "accountType";
    accountTypeSelect.required = true;

    const accountTypePlaceholder = document.createElement("option");
    accountTypePlaceholder.value = "";
    accountTypePlaceholder.textContent = "Pick Account Type";
    accountTypePlaceholder.disabled = true;
    accountTypePlaceholder.selected = true;
    accountTypeSelect.appendChild(accountTypePlaceholder);

    accountTypes.forEach(accountType => {
        const option = document.createElement("option");
        option.value = accountType;
        option.textContent = accountType;
        accountTypeSelect.appendChild(option);
    });

    divContainer.appendChild(accountTypeSelect);

    /* Currency select */
    const currencies = ["JPY", "EUR", "USD", "GBP"];

    const currencySelect = document.createElement("select");
    currencySelect.classList.add("select-input");
    currencySelect.name = "currency";
    currencySelect.required = true;

    const currencyPlaceholder = document.createElement("option");
    currencyPlaceholder.value = "";
    currencyPlaceholder.textContent = "Pick Account Currency";
    currencyPlaceholder.disabled = true;
    currencyPlaceholder.selected = true;
    currencySelect.appendChild(currencyPlaceholder);

    currencies.forEach(currency => {
        const option = document.createElement("option");
        option.value = currency;
        option.textContent = currency;
        currencySelect.appendChild(option);
    });

    divContainer.appendChild(currencySelect);

    /* Submit button */
    const submitButton = document.createElement("button");
    submitButton.textContent = "Create account";
    submitButton.classList.add("select-input");

    submitButton.addEventListener("click", async () => {
        const accountType = accountTypeSelect.value;
        const currency = currencySelect.value;

        if (!accountType || !currency) {
            alert("Please pick both account type and currency");
            return;
        }
    
        try {
            const response = await fetch("/api/account/create", 
            {method: "POST", headers: { "Content-Type": "application/json" }, 
            body: JSON.stringify({ 
                account_name: accountType, 
                currency: currency 
                })
            });

            if (!response.ok) {
                const errorData = await response.json().catch(() => ({}));
                const detail = errorData.detail;
                const message = Array.isArray(detail)
                    ? detail.map(d => d.msg).join(", ")
                    : detail || `Request failed: ${response.status}`;
                throw new Error(message);
            }

            const data = await response.json();
            console.log(data);

        }
        catch {
            console.error(error)
            alert(error.message);
        }

    });

    divContainer.appendChild(submitButton);

    showScreen.appendChild(divContainer);
});


const buttonDeposit = document.querySelector("#deposit-money")

buttonDeposit.addEventListener("click", async () => {
    showScreen.replaceChildren();

    const divContainer = document.createElement("div");

    /* Deposit value*/
    const depositInput = document.createElement("input");
    depositInput.classList.add("value-input")
    depositInput.placeholder = "Deposit value"
    divContainer.appendChild(depositInput);


    /* Account ID value*/

    const accountIdInput = document.createElement("input");
    accountIdInput.classList.add("value-input")
    accountIdInput.placeholder = "account_id (Show Accounts)"

    divContainer.appendChild(accountIdInput);



    /* Submit button */
    const submitButton = document.createElement("button");
    submitButton.textContent = "Deposit";
    submitButton.classList.add("select-input");

    submitButton.addEventListener("click", async () => {

        if (!accountIdInput.value || !depositInput.value) {
            alert("Enter both account ID and amount");
            return;
        }
        
        try {
            const response = await fetch(`/api/account/deposit?account_id=${encodeURIComponent(accountIdInput.value)}`, 
            {method: "POST", headers: { "Content-Type": "application/json" }, 
            body: JSON.stringify({ 
                amount_to_deposit: depositInput.value 
                })
            });

            if (!response.ok) {
                const errorData = await response.json().catch(() => ({}));
                const detail = errorData.detail;
                const message = Array.isArray(detail)
                    ? detail.map(d => d.msg).join(", ")
                    : detail || `Request failed: ${response.status}`;
                throw new Error(message);
            }
            const data = await response.json();
            console.log(data);

        }
        catch (error) {
            console.error(error)
            alert(error.message);
        }

    });

    divContainer.appendChild(submitButton);
    showScreen.appendChild(divContainer);

});


const buttonWithdraw = document.querySelector("#withdraw-money")

buttonWithdraw.addEventListener("click", async () => {
    showScreen.replaceChildren();
    
    
    const divContainer = document.createElement("div");

    /* Withdraw value*/
    const withdrawInput = document.createElement("input");
    withdrawInput.classList.add("value-input")
    withdrawInput.placeholder = "Withdraw value"
    divContainer.appendChild(withdrawInput);

    /* Account ID value*/

    const accountIdInput = document.createElement("input");
    accountIdInput.classList.add("value-input")
    accountIdInput.placeholder = "account_id (Show Accounts)"
    divContainer.appendChild(accountIdInput);

    /* Submit button */
    const submitButton = document.createElement("button");
    submitButton.textContent = "Withdraw";
    submitButton.classList.add("select-input");

    submitButton.addEventListener("click", async () => {
        try {

            if (!accountIdInput.value || !withdrawInput.value) {
                alert("Enter both account ID and amount");
            return;
        }

            const response = await fetch(`/api/account/withdraw?account_id=${encodeURIComponent(accountIdInput.value)}`, 
            {method: "POST", headers: { "Content-Type": "application/json" }, 
            body: JSON.stringify({  
                amount_to_withdraw: withdrawInput.value 
                })
            });

            if (!response.ok) {
                const errorData = await response.json().catch(() => ({}));
                const detail = errorData.detail;
                const message = Array.isArray(detail)
                    ? detail.map(d => d.msg).join(", ")
                    : detail || `Request failed: ${response.status}`;
                throw new Error(message);
            }
            const data = await response.json();
            console.log(data);

        }
        catch (error) {
            console.error(error)
            alert(error.message);
        }

    });

    divContainer.appendChild(submitButton);
    showScreen.appendChild(divContainer);

});





const buttonTransfere = document.querySelector("#transfere-money")

buttonTransfere.addEventListener("click", async () => {
    showScreen.replaceChildren();

    const divContainer = document.createElement("div");

    /* Transfere value*/
    const transfereInput = document.createElement("input");
    transfereInput.classList.add("value-input")
    transfereInput.placeholder = "Transfere value"
    divContainer.appendChild(transfereInput);

    /* Account ID value*/
    const accountIdInputFrom = document.createElement("input");
    accountIdInputFrom.classList.add("value-input")
    accountIdInputFrom.placeholder = "account_id from (Show Accounts)"
    divContainer.appendChild(accountIdInputFrom);

    /* Account ID value*/
    const accountIdInputTo = document.createElement("input");
    accountIdInputTo.classList.add("value-input")
    accountIdInputTo.placeholder = "account_id to (Show Accounts)"
    divContainer.appendChild(accountIdInputTo);



    /* Submit button */
    const submitButton = document.createElement("button");
    submitButton.textContent = "Transfere";
    submitButton.classList.add("select-input");

    submitButton.addEventListener("click", async () => {
        try {
            const response = await fetch("/api/account/transfer", 
            {method: "POST", headers: { "Content-Type": "application/json" }, 
            body: JSON.stringify({ 
                acc_from: accountIdInputFrom.value, 
                acc_to: accountIdInputTo.value,
                transfer_amount: transfereInput.value
                })
            });

            if (!response.ok) {
                const errorData = await response.json().catch(() => ({}));
                const detail = errorData.detail;
                const message = Array.isArray(detail)
                    ? detail.map(d => d.msg).join(", ")
                    : detail || `Request failed: ${response.status}`;
                throw new Error(message);
            }
            const data = await response.json();
            console.log(data);
        }
        catch (error) {
            console.error(error)
            alert(error.message);
        }

    });

    divContainer.appendChild(submitButton);
    showScreen.appendChild(divContainer);

});