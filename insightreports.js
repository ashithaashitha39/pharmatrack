document.addEventListener('DOMContentLoaded', function() {
    const buttons = document.querySelectorAll('.sidebar-btn');
    const content = document.getElementById('module-content');
    const title = document.getElementById('module-title');

    buttons.forEach(btn => {
        btn.addEventListener('click', () => {
            const module = btn.dataset.module;
            loadModule(module);
        });
    });

    function loadModule(module) {
        fetch(`/insights/${module}-data/`)
        .then(res => res.json())
        .then(data => {
            // Update title
            title.innerHTML = `<h2>${data.module_name} Report</h2>`;
            // Clear previous content
            content.innerHTML = '';

            // Add charts dynamically
            data.charts.forEach((chart, index) => {
                const container = document.createElement('div');
                container.classList.add('chart-container');
                container.innerHTML = `<canvas id="chart${index}"></canvas>`;
                content.appendChild(container);

                new Chart(document.getElementById(`chart${index}`), {
                    type: chart.type,
                    data: chart.data,
                    options: chart.options
                });
            });
        })
        .catch(err => {
            content.innerHTML = `<p>Error loading module data.</p>`;
            console.error(err);
        });
    }
});

const buttons = document.querySelectorAll(".sidebar-btn");
const title = document.getElementById("module-title");
const content = document.getElementById("module-content");

// ACTIVE BUTTON HANDLING
buttons.forEach(btn => {
    btn.addEventListener("click", () => {

        // remove active from all
        buttons.forEach(b => b.classList.remove("active"));

        // add active
        btn.classList.add("active");

        // loading effect
        content.innerHTML = `<div class="skeleton"></div>`;

        // simulate API delay (like real dashboard)
        setTimeout(() => {
            loadModule(btn.dataset.module);
        }, 600);
    });
});

// MODULE LOADER
function loadModule(module) {

    title.innerHTML = `<h2>${module.toUpperCase()} REPORT</h2>`;

    content.classList.add("fade-in");

    // You will replace this with Django API response charts
    content.innerHTML = `
        <h3>📊 ${module} Analytics</h3>
        <p>Graph data loaded successfully</p>
        <div style="height:300px; display:flex; align-items:center; justify-content:center;">
            📈 Chart will render here
        </div>
    `;

    setTimeout(() => {
        content.classList.remove("fade-in");
    }, 400);
}

// TOAST FUNCTION (for future alerts)
function showToast(message) {
    const toast = document.createElement("div");
    toast.className = "toast";
    toast.innerText = message;

    document.body.appendChild(toast);

    setTimeout(() => {
        toast.remove();
    }, 3000);
}