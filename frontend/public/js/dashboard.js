
const mainBody = document.querySelector(".main-dash")
const loadingBody = document.querySelector(".loading-dash")
const loadingText = document.querySelector(".loading-text")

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
        


        
    }
    catch (error) {
        loadingText.textContent = "Something failed"
        console.error(error)
    }
}

loadUser();

