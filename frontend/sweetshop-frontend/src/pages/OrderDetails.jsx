import { useEffect, useState } from "react";
import { useParams } from "react-router-dom";
import API from "../api/api";

export default function OrderDetails() {
  const { id } = useParams();
  const [order, setOrder] = useState(null);

  useEffect(() => {
    API.get(`/order/${id}`)
      .then(res => setOrder(res.data))
      .catch(err => console.error(err));
  }, [id]);

  if (!order) return <p>Loading...</p>;

  return (
    <div style={{ padding: "20px" }}>
      <h2>Order #{order.order_id}</h2>
      <p><b>Customer:</b> {order.customer_name}</p>
      <p><b>Total:</b> ₹{order.total_amount}</p>

      <h3>Items</h3>
      <table border="1" cellPadding="10">
        <thead>
          <tr>
            <th>Sweet</th>
            <th>Qty</th>
            <th>Price</th>
            <th>Total</th>
          </tr>
        </thead>
        <tbody>
          {order.items.map((i, idx) => (
            <tr key={idx}>
              <td>{i.sweet_name}</td>
              <td>{i.quantity}</td>
              <td>₹{i.price_each}</td>
              <td>₹{i.total_price}</td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}
