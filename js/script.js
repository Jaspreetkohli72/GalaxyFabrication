// Dark Mode Toggle
const darkModeToggle = document.getElementById("dark-mode-toggle");
const html = document.documentElement;

// Initialize dark mode from localStorage
function initializeDarkMode() {
	const savedMode = localStorage.getItem("dark-mode");

	// Default to light mode (no dark class)
	// Only add dark class if explicitly saved as 'true'
	if (savedMode === "true") {
		html.classList.add("dark");
	} else {
		html.classList.remove("dark");
		// Ensure light mode is the default
		localStorage.removeItem("dark-mode");
	}
}

// Toggle dark mode and save preference
if (darkModeToggle) {
	darkModeToggle.addEventListener("click", () => {
		html.classList.toggle("dark");
		if (html.classList.contains("dark")) {
			localStorage.setItem("dark-mode", "true");
		} else {
			localStorage.removeItem("dark-mode");
		}
	});
}

// Initialize on page load
document.addEventListener("DOMContentLoaded", initializeDarkMode);
initializeDarkMode();

// Contact Form Submission (using Formspree or direct form handling)
const contactForm = document.getElementById("contactForm");

if (contactForm) {
	contactForm.addEventListener("submit", function (e) {
		e.preventDefault();

		// Get form data
		const formData = {
			name: document.getElementById("name").value,
			email: document.getElementById("email").value,
			phone: document.getElementById("phone").value,
			company: document.getElementById("company").value,
			message: document.getElementById("message").value,
		};

		// Validate form
		if (!formData.name || !formData.email || !formData.message) {
			showAlert("Please fill in all required fields", "warning");
			return;
		}

		// Validate email
		const emailRegex = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;
		if (!emailRegex.test(formData.email)) {
			showAlert("Please enter a valid email address", "warning");
			return;
		}

		// Send data using FormData API
		sendFormData(formData);
	});
}

function sendFormData(data) {
	const submitBtn = document.querySelector('button[type="submit"]');
	const originalText = submitBtn.textContent;

	submitBtn.disabled = true;
	submitBtn.textContent = "Sending...";

	// Using GitHub Pages compatible method - send to Formspree
	fetch("https://formspree.io/f/xvoylqgk", {
		method: "POST",
		headers: {
			Accept: "application/json",
			"Content-Type": "application/json",
		},
		body: JSON.stringify({
			name: data.name,
			email: data.email,
			phone: data.phone,
			company: data.company,
			message: data.message,
		}),
	})
		.then((response) => {
			if (response.ok) {
				showAlert(
					"Message sent successfully! We'll get back to you soon.",
					"success"
				);
				contactForm.reset();
			} else {
				showAlert(
					"There was an error sending your message. Please try again.",
					"danger"
				);
			}
		})
		.catch((error) => {
			console.error("Error:", error);
			showAlert(
				"There was an error sending your message. Please try again.",
				"danger"
			);
		})
		.finally(() => {
			submitBtn.disabled = false;
			submitBtn.textContent = originalText;
		});
}

function showAlert(message, type) {
	const alertContainer = document.getElementById("alertContainer");
	if (!alertContainer) return;

	const alert = document.createElement("div");
	alert.className = `alert alert-${type} alert-dismissible fade show`;
	alert.role = "alert";
	alert.innerHTML = `
        ${message}
        <button type="button" class="btn-close" data-bs-dismiss="alert"></button>
    `;

	alertContainer.innerHTML = "";
	alertContainer.appendChild(alert);

	// Auto-dismiss after 5 seconds
	setTimeout(() => {
		alert.remove();
	}, 5000);
}
