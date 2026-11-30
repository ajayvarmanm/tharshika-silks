
document.addEventListener("DOMContentLoaded", function () {

    // PASSWORD SHOW / HIDE
    const passwordInput = document.getElementById("id_password");
    const toggleButton = document.getElementById("togglePassword");

    if (passwordInput && toggleButton) {
        toggleButton.addEventListener("click", function () {

            const isPassword = passwordInput.type === "password";

            passwordInput.type = isPassword ? "text" : "password";
            toggleButton.textContent = isPassword ? "HIDE" : "SHOW";
            toggleButton.setAttribute(
                "aria-label",
                isPassword ? "Hide password" : "Show password"
            );

        });
    }

    // LOGIN ENTRANCE ANIMATION
    const container = document.querySelector(".login-container");

    if (container) {
        container.classList.add("login-loaded");
    }

    // GOLD PARTICLES
    const background = document.querySelector(".login-background");

    if (background && !window.matchMedia("(prefers-reduced-motion: reduce)").matches) {

        for (let i = 0; i < 22; i++) {

            const particle = document.createElement("span");

            particle.className = "gold-particle";

            particle.style.left = Math.random() * 100 + "%";
            particle.style.animationDelay = Math.random() * 12 + "s";
            particle.style.animationDuration = (8 + Math.random() * 10) + "s";

            background.appendChild(particle);
        }
    }

});
