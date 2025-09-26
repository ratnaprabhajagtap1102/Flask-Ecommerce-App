// Auto-hide flash messages after 3 seconds
document.addEventListener("DOMContentLoaded", function () {
    const flashMessages = document.querySelectorAll(".flash");
    flashMessages.forEach(msg => {
        setTimeout(() => {
            msg.style.display = "none";
        }, 3000);
    });
});

// Confirm before deleting a product
document.addEventListener("click", function (event) {
    if (event.target.classList.contains("delete-btn")) {
        const confirmDelete = confirm("Are you sure you want to delete this product?");
        if (!confirmDelete) {
            event.preventDefault();
        }
    }
});
