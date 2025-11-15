document.addEventListener("DOMContentLoaded", function () {
	// Theme switcher logic
	const themeSwitcher = document.getElementById("theme-switcher");
	if (themeSwitcher) {
		// Set initial icon based on theme
		const htmlElement = document.documentElement;
		const icon = themeSwitcher.querySelector(".material-symbols-outlined");
		icon.textContent =
			htmlElement.getAttribute("data-bs-theme") === "light"
				? "dark_mode"
				: "light_mode";

		themeSwitcher.addEventListener("click", () => {
			const currentTheme = htmlElement.getAttribute("data-bs-theme");
			const newTheme = currentTheme === "light" ? "dark" : "light";
			htmlElement.setAttribute("data-bs-theme", newTheme);

			// Update icon
			icon.textContent = newTheme === "light" ? "dark_mode" : "light_mode";
		});
	}
});
