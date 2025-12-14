import { useEffect, useState } from "react";
import API from "../api/api";

export default function OrderHistory() {
  const [orders, setOrders] = useState([]);
  const [selectedOrder, setSelectedOrder] = useState(null);

  useEffect(() => {
    API.get("/orders", {
      headers: {
        Authorization: `Bearer ${localStorage.getItem("token")}`,
      },
    })
      .then((res) => setOrders(res.data))
      .catch((err) => console.error(err));
  }, []);

  const viewDetails = async (orderId) => {
    try {
      const res = await API.get(`/order/${orderId}`, {
        headers: {
          Authorization: `Bearer ${localStorage.getItem("token")}`,
        },
      });
      setSelectedOrder(res.data);
    } catch (err) {
      alert("Failed to load order details");
    }
  };

  const downloadInvoice = async (orderId) => {
    try {
      const response = await API.get(`/order/${orderId}/invoice`, {
        responseType: "blob",
        headers: {
          Authorization: `Bearer ${localStorage.getItem("token")}`,
        },
      });

      const blob = new Blob([response.data], { type: "application/pdf" });
      const url = window.URL.createObjectURL(blob);

      const link = document.createElement("a");
      link.href = url;
      link.download = `invoice_${orderId}.pdf`;
      document.body.appendChild(link);
      link.click();
      link.remove();

      window.URL.revokeObjectURL(url);
    } catch (error) {
      alert("Failed to download invoice");
    }
  };

  return (
    <div style={{ padding: "20px" }}>
      <h2>Order History (Admin)</h2>

      {orders.length === 0 ? (
        <p>No orders found</p>
      ) : (
        <table border="1" cellPadding="10">
          <thead>
            <tr>
              <th>ID</th>
              <th>Customer</th>
              <th>Total</th>
              <th>Actions</th>
            </tr>
          </thead>
          <tbody>
            {orders.map((o) => (
              <tr key={o.id}>
                <td>{o.id}</td>
                <td>{o.customer_name}</td>
                <td>₹{o.total_amount}</td>
                <td>
                  <button onClick={() => viewDetails(o.id)}>View</button>{" "}
                  <button onClick={() => downloadInvoice(o.id)}>Invoice</button>
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      )}

      {selectedOrder && (
        <div style={{ marginTop: "30px" }}>
          <h3>Order Details</h3>
          <p>
            <b>Customer:</b> {selectedOrder.customer_name}
          </p>
          <p>
            <b>Total:</b> ₹{selectedOrder.total_amount}
          </p>

          <ul>
            {selectedOrder.items.map((item, index) => (
              <li key={index}>
                {item.sweet_name} — Qty: {item.quantity} — ₹
                {item.total_price}
              </li>
            ))}
          </ul>
        </div>
      )}
    </div>
  );
}
