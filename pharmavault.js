document.addEventListener("DOMContentLoaded", function () {

    const input = document.getElementById("searchInput");
    const tableBody = document.querySelector("tbody");

    input.addEventListener("keyup", function () {

        let query = input.value;

        fetch(`/ajax-search/?q=${query}`)
            .then(response => response.json())
            .then(data => {

                let rows = "";

                data.data.forEach(item => {
                    rows += `
                        <tr>
                            <td>${item.name}</td>
                            <td>${item.batch_number}</td>
                            <td>${item.stock}</td>
                            <td>${item.expiry}</td>
                        </tr>
                    `;
                });

                tableBody.innerHTML = rows;
            });
    });

});