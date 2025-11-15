document.addEventListener("DOMContentLoaded", function() {
    // Load header
    fetch("layout/_header.html")
        .then(response => response.text())
        .then(data => {
            document.getElementById("header-placeholder").innerHTML = data;
            
            // Theme switcher logic
            const themeSwitcher = document.getElementById("theme-switcher");
            if (themeSwitcher) {
                themeSwitcher.addEventListener("click", () => {
                    const htmlElement = document.documentElement;
                    const currentTheme = htmlElement.getAttribute("data-bs-theme");
                    const newTheme = currentTheme === "light" ? "dark" : "light";
                    htmlElement.setAttribute("data-bs-theme", newTheme);
                    
                    // Update icon
                    const icon = themeSwitcher.querySelector(".material-symbols-outlined");
                    icon.textContent = newTheme === "light" ? "dark_mode" : "light_mode";
                });
            }
        });

    // Load footer
    fetch("layout/_footer.html")
        .then(response => response.text())
        .then(data => {
            document.getElementById("footer-placeholder").innerHTML = data;
        });
});