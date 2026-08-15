const API_URL = "http://127.0.0.1:8000";


/* ============================
   HELPERS
============================ */

async function apiFetch(path, options = {}) {

    const response = await fetch(
        `${API_URL}${path}`,
        {
            headers: {
                "Content-Type": "application/json"
            },
            ...options
        }
    );

    if (!response.ok) {

        const error = await response.json().catch(() => ({}));

        throw new Error(
            error.detail || response.statusText
        );

    }

    return response.json();

}


function formatINR(value) {

    return "₹" + Number(
        value
    ).toLocaleString("en-IN");

}


function getStatusClass(status) {

    return (
        "status-" +
        status.toLowerCase()
    );

}


const ALL_STATUSES = [

    "ORDERED",

    "PICKED_UP",

    "SHIPPED",

    "DELIVERED",

    "RETURNED",

    "RTO",

    "CANCELLED"

];


function createStatusOptions(currentStatus) {

    return ALL_STATUSES
        .map(

            status => `

                <option
                    value="${status}"

                    ${
                        status ===
                        currentStatus

                            ? "selected"

                            : ""
                    }
                >

                    ${status}

                </option>

            `

        )
        .join("");

}



/* ============================
   DASHBOARD API
============================ */

async function loadDashboard() {

    if (
        !document.getElementById(
            "totalOrders"
        )
    ) {
        return;
    }

    try {

        const data =
            await apiFetch("/dashboard");


        document.getElementById(
            "totalOrders"
        ).innerText =
            data.total_orders;


        document.getElementById(
            "delivered"
        ).innerText =
            data.delivered;


        document.getElementById(
            "returned"
        ).innerText =
            data.returned;


        document.getElementById(
            "rto"
        ).innerText =
            data.rto;


        document.getElementById(
            "cancelled"
        ).innerText =
            data.cancelled;


        document.getElementById(
            "revenue"
        ).innerText =
            formatINR(
                data.total_revenue
            );


        document.getElementById(
            "netProfit"
        ).innerText =
            formatINR(
                data.net_profit
            );


    } catch (error) {

        console.error(
            "Dashboard API error:",
            error
        );

        document.getElementById(
            "netProfit"
        ).innerText = "API offline";

    }

}



/* ============================
   ADD ORDER
============================ */

async function setupOrderForm() {

    const form =
        document.getElementById(
            "orderForm"
        );

    if (!form) {
        return;
    }

    const messageEl =
        document.getElementById(
            "formMessage"
        );

    const submitBtn =
        form.querySelector(
            "button[type=submit]"
        );


    form.addEventListener(
        "submit",
        async function (event) {

            event.preventDefault();

            submitBtn.disabled = true;

            messageEl.innerText =
                "Creating order...";


            try {

                const orderNumber =
                    document.getElementById(
                        "orderNumber"
                    ).value.trim();

                const customerName =
                    document.getElementById(
                        "customerName"
                    ).value.trim();

                const productName =
                    document.getElementById(
                        "productName"
                    ).value.trim();

                const productCost =
                    Number(
                        document.getElementById(
                            "productCost"
                        ).value
                    );

                const sellingPrice =
                    Number(
                        document.getElementById(
                            "sellingPrice"
                        ).value
                    );

                const shippingCost =
                    Number(
                        document.getElementById(
                            "shippingCost"
                        ).value
                    ) || 0;

                const rtoCost =
                    Number(
                        document.getElementById(
                            "rtoCost"
                        ).value
                    ) || 0;

                const otherCost =
                    Number(
                        document.getElementById(
                            "otherCost"
                        ).value
                    ) || 0;

                const status =
                    document.getElementById(
                        "orderStatus"
                    ).value;


                // 1. Find or create customer
                let customer = await findOrCreateCustomer(
                    customerName
                );

                // 2. Find or create product
                let product = await findOrCreateProduct(
                    productName,
                    productCost,
                    sellingPrice
                );

                // 3. Create the order
                await apiFetch("/orders", {

                    method: "POST",

                    body: JSON.stringify({

                        order_number: orderNumber,

                        customer_id: customer.id,

                        product_id: product.id,

                        quantity: 1,

                        selling_price: sellingPrice,

                        shipping_cost: shippingCost,

                        rto_cost: rtoCost,

                        other_cost: otherCost,

                        status: status

                    })

                });


                messageEl.innerText =
                    "Order created successfully ✅";

                form.reset();

                submitBtn.disabled = false;


                setTimeout(
                    () => {

                        window.location.href =
                            "orders.html";

                    },
                    800
                );

            } catch (error) {

                console.error(error);

                messageEl.innerText =
                    "Error: " +
                    error.message;

                submitBtn.disabled = false;

            }

        }
    );

}


async function findOrCreateCustomer(name) {

    const customers =
        await apiFetch("/customers");

    const found =
        customers.find(
            customer =>
                customer.name.toLowerCase() ===
                name.toLowerCase()
        );

    if (found) {
        return found;
    }

    return apiFetch("/customers", {

        method: "POST",

        body: JSON.stringify({
            name: name
        })

    });

}


async function findOrCreateProduct(
    name,
    costPrice,
    sellingPrice
) {

    const products =
        await apiFetch("/products");

    const found =
        products.find(
            product =>
                product.name.toLowerCase() ===
                name.toLowerCase()
        );

    if (found) {
        return found;
    }

    return apiFetch("/products", {

        method: "POST",

        body: JSON.stringify({

            name: name,

            cost_price: costPrice,

            selling_price: sellingPrice

        })

    });

}



/* ============================
   ORDERS TABLE
============================ */

async function loadOrdersTable() {

    const tableBody =
        document.getElementById(
            "ordersBody"
        );

    if (!tableBody) {
        return;
    }

    tableBody.innerHTML =
        "<tr><td colspan='7'>Loading orders...</td></tr>";

    try {

        const orders =
            await apiFetch("/orders");

        tableBody.innerHTML = "";


        orders.forEach(order => {

            const profit =
                Number(
                    order.profit_loss
                );

            const row =
                document.createElement(
                    "tr"
                );

            row.innerHTML = `

                <td>
                    ${order.order_number}
                </td>

                <td>
                    ${order.customer}
                </td>

                <td>
                    ${order.product}
                </td>

                <td>
                    ${formatINR(
                        order.selling_price
                    )}
                </td>

                <td>

                    <span
                        class="
                        status
                        ${getStatusClass(
                            order.status
                        )}
                        "
                    >

                        ${order.status}

                    </span>

                </td>

                <td
                    class="
                    ${
                        profit >= 0
                            ? "profit-positive"
                            : "profit-negative"
                    }
                    "
                >

                    ${
                        profit >= 0
                            ? "+"
                            : "-"
                    }

                    ${formatINR(
                        Math.abs(profit)
                    )}

                </td>

                <td>

                    <select
                        class="status-select"

                        onchange="
                            updateOrderStatus(
                                ${order.id},
                                this.value
                            )
                        "
                    >

                        ${createStatusOptions(
                            order.status
                        )}

                    </select>

                </td>

            `;

            tableBody.appendChild(
                row
            );

        });

    } catch (error) {

        console.error(error);

        tableBody.innerHTML =
            "<tr><td colspan='7'>Error loading orders: " +
            error.message +
            "</td></tr>";

    }

}



/* ============================
   UPDATE STATUS
============================ */

async function updateOrderStatus(
    orderId,
    newStatus
) {

    try {

        await apiFetch(
            `/orders/${orderId}/status`,
            {

                method: "PUT",

                body: JSON.stringify({
                    status: newStatus
                })

            }
        );

        await loadOrdersTable();

        await loadDashboard();

    } catch (error) {

        console.error(error);

        alert(
            "Error updating status: " +
            error.message
        );

        await loadOrdersTable();

    }

}



/* ============================
   RECENT ORDERS
============================ */

async function loadRecentOrders() {

    const tableBody =
        document.getElementById(
            "recentOrdersBody"
        );

    if (!tableBody) {
        return;
    }

    try {

        const orders =
            await apiFetch("/orders");

        tableBody.innerHTML = "";

        orders
            .slice(-5)
            .reverse()
            .forEach(order => {

                const profit =
                    Number(
                        order.profit_loss
                    );

                const row =
                    document.createElement(
                        "tr"
                    );

                row.innerHTML = `

                    <td>
                        ${order.order_number}
                    </td>

                    <td>
                        ${order.customer}
                    </td>

                    <td>
                        ${order.product}
                    </td>

                    <td>

                        <span
                            class="
                            status
                            ${getStatusClass(
                                order.status
                            )}
                            "
                        >

                            ${order.status}

                        </span>

                    </td>

                    <td>
                        ${formatINR(
                            order.selling_price
                        )}
                    </td>

                    <td
                        class="
                        ${
                            profit >= 0
                                ? "profit-positive"
                                : "profit-negative"
                        }
                        "
                    >

                        ${
                            profit >= 0
                                ? "+"
                                : "-"
                        }

                        ${formatINR(
                            Math.abs(profit)
                        )}

                    </td>

                `;

                tableBody.appendChild(
                    row
                );

            });

    } catch (error) {

        console.error(error);

    }

}



/* ============================
   PAGE START
============================ */

setupOrderForm();

loadOrdersTable();

loadRecentOrders();

loadDashboard();
