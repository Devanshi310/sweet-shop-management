import { useState } from "react";
import { createOrder, downloadInvoice } from "../api/orders";

function Orders() {
  const [orderId, setOrderId] = useState("");

  const placeOrder = async () => {
    const res = await createOrder({
      customer_name: "Walk-in Customer",
      items: [
        { sweet_id: 1, quantity: 2 }
      ]
    });

    alert(`Order placed! ID: ${res.data.order_id}`);
  };

  const getInvoice = async () => {
    const res = await downloadInvoice(orderId);

    const url = window.URL.createObjectURL(new Blob([res.data]));
    const link = document.createElement("a");
    link.href = url;
    link.setAttribute("download", `invoice_${orderId}.pdf`);
    document.body.appendChild(link);
    link.click();
  };

  return (
    <div>
      <h2>Orders</h2>

      <button onClick={placeOrder}>Place Sample Order</button>

      <br /><br />

      <input
        placeholder="Order ID"
        value={orderId}
        onChange={(e) => setOrderId(e.target.value)}
      />

      <button onClick={getInvoice}>Download Invoice</button>
    </div>
  );
}

export default Orders;
