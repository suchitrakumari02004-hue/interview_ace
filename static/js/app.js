document.addEventListener("DOMContentLoaded", function () {

    console.log("InterviewAI Loaded Successfully");

    // Resume upload validation
    const resumeInput = document.getElementById("resume");

    if (resumeInput) {
        resumeInput.addEventListener("change", function () {

            const file = this.files[0];

            if (file) {

                // Check PDF format
                if (file.type !== "application/pdf") {
                    alert("Only PDF resume is allowed!");
                    this.value = "";
                    return;
                }

                // Check file size (5MB)
                if (file.size > 5 * 1024 * 1024) {
                    alert("File size should be less than 5MB!");
                    this.value = "";
                    return;
                }

                console.log("Resume Selected:", file.name);
            }

        });
    }


    // Upload button loading effect
    const uploadForm = document.querySelector("form");

    if (uploadForm) {

        uploadForm.addEventListener("submit", function () {

            const button = document.querySelector("button[type='submit']");

            if (button) {
                button.innerHTML = "Analyzing Resume...";
                button.disabled = true;
            }

        });

    }


    // ATS Score Animation
    const progressBar = document.querySelector(".progress-bar");

    if (progressBar) {

        const score = progressBar.getAttribute("aria-valuenow");

        setTimeout(() => {
            progressBar.style.width = score + "%";
        }, 500);

    }

});