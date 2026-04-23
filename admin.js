//admin module javascript
DocumentFragment.addEventListener("DOMContentLoaded", function () {
    console.log("Admin module loaded successfully");
    //Welcome message
    alert("Welcom to Pharmatrack Admin Panel");
    //Button click handling
    const adminButtons=
document.querySelectorAll(".admin-btn");
    adminButtons.forEach(function(button) {
        button.addEventListener("click",function () {
            alert(this.innerText+"clicked");
        });
    });
    });