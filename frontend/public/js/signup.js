const loginForm = document.querySelector("#login-form");

loginForm.addEventListener("submit", async (event) => {
    event.preventDefault();
    try {
        let response = await fetch("/api/user/register", 
            {method: "POST", headers: { "Content-Type": "application/json" }, 
            body: JSON.stringify({ 
                name: loginForm.elements.name.value,
                email: loginForm.elements.email.value, 
                password: loginForm.elements.password.value 
            })
        });

        if (!response.ok) {
            const data = await response.json();
            throw new Error(data.detail);
        }
        response = await fetch("/api/user/login", 
            {method: "POST", headers: { "Content-Type": "application/json" }, 
            body: JSON.stringify({ 
                email: loginForm.elements.email.value, 
                password: loginForm.elements.password.value 
            })
        });

        if (!response.ok) {
            const data = await response.json();
            throw new Error(data.detail);
        }
        window.location.replace("/dashboard.html");
    }
    catch (error) {
        console.error(error);
    }
});




