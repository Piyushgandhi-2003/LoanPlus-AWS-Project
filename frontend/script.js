/*
 * Same-origin API path: Nginx (or the frontend-facing load balancer/proxy)
 * forwards /api/* requests to the private backend target.
 */
const BACKEND_API_URL = "";

const loanForm = document.getElementById("loanForm");
if (loanForm) {
  loanForm.addEventListener("submit", async (event) => {
    event.preventDefault();

    const alertBox = document.getElementById("alert-box");
    alertBox.style.display = "none";

    const payload = {
      fullName: document.getElementById("fullName").value.trim(),
      email: document.getElementById("email").value.trim(),
      mobileNumber: document.getElementById("mobileNumber").value.trim(),
      uidNumber: document.getElementById("uidNumber").value.trim(),
      panNumber: document.getElementById("panNumber").value.trim(),
      cibilScore: document.getElementById("cibilScore").value.trim(),
      loanType: document.getElementById("loanType").value
    };

    try {
      const response = await fetch(`${BACKEND_API_URL}/api/apply`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(payload)
      });

      const result = await response.json().catch(() => ({}));
      alertBox.className = response.ok ? "alert-success" : "alert-error";
      alertBox.textContent = response.ok
        ? (result.message || "Application submitted successfully!")
        : (result.error || "Failed to submit application.");
      alertBox.style.display = "block";

      if (response.ok) loanForm.reset();
    } catch (error) {
      alertBox.className = "alert-error";
      alertBox.textContent = "Could not connect to the application service. Please try again later.";
      alertBox.style.display = "block";
      console.error("Application request failed:", error);
    }
  });
}
