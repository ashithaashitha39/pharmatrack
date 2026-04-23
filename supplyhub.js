console.log("SupplyHub JS Loaded");

// ----------------------
// 1) NAVIGATION FUNCTIONS
// ----------------------
window.goToSuppliers = function() {
    window.location.href = window.suppliersUrl;
}

window.goToPurchaseOrders = function() {
    window.location.href = window.purchaseOrdersUrl;
}

window.goToDistribution = function() {
    window.location.href = window.distributionUrl;
}

window.goToReports = function() {
    window.location.href = window.reportsUrl;
}

// ----------------------
// 2) RUN AFTER PAGE LOAD
// ----------------------
document.addEventListener("DOMContentLoaded", function () {

    // ----------------------
    // FLOATING ICONS ANIMATION
    // ----------------------
    const floats = document.querySelectorAll(".floating-icon");
    floats.forEach(icon => animateFloat(icon));

    function animateFloat(el) {
        let x = Math.random() * window.innerWidth;
        let y = Math.random() * window.innerHeight;
        let angle = Math.random() * 360;
        let speed = 0.5 + Math.random();

        function move() {
            angle += speed;
            x += Math.sin(angle / 50);
            y += Math.cos(angle / 50);
            el.style.transform = `translate(${x}px, ${y}px) rotate(${angle}deg)`;
            requestAnimationFrame(move);
        }
        move();
    }

    // ----------------------
    // OPTIONAL: TOAST MESSAGE FUNCTION
    // ----------------------
    window.showToast = function(message, duration = 3000) {
        const toast = document.createElement("div");
        toast.className = "toast-alert";
        toast.innerText = message;
        document.body.appendChild(toast);

        setTimeout(() => {
            toast.style.opacity = "0";
            setTimeout(() => toast.remove(), 500);
        }, duration);
    }

});