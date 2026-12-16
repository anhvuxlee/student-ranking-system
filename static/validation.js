// English form validation for the Student Ranking System.
document.addEventListener("DOMContentLoaded", () => {
  const forms = document.querySelectorAll(".auth-form");

  forms.forEach((form) => {
    const fields = Array.from(form.querySelectorAll("input"));

    const englishMessage = (field) => {
      const label = field.closest("label")?.childNodes[0]?.textContent?.trim() || "This field";
      const value = field.value.trim();

      if (field.required && !value) {
        return `${label} is required.`;
      }
      if (field.name === "username" && value.length < 3) {
        return "Username must contain at least 3 characters.";
      }
      if (field.name === "password" && value.length < 8) {
        return "Password must contain at least 8 characters.";
      }
      if (field.name === "confirm_password") {
        const password = form.querySelector('input[name="password"]')?.value || "";
        if (value.length < 8) {
          return "Please enter at least 8 characters to confirm your password.";
        }
        if (value !== password) {
          return "Passwords do not match.";
        }
      }
      return "";
    };

    fields.forEach((field) => {
      field.addEventListener("input", () => field.setCustomValidity(""));
      field.addEventListener("blur", () => {
        field.setCustomValidity(englishMessage(field));
      });
    });

    form.addEventListener("submit", (event) => {
      let firstInvalid = null;
      fields.forEach((field) => {
        const message = englishMessage(field);
        field.setCustomValidity(message);
        if (message && !firstInvalid) firstInvalid = field;
      });

      if (firstInvalid) {
        event.preventDefault();
        firstInvalid.reportValidity();
        firstInvalid.focus();
      }
    });
  });
});
