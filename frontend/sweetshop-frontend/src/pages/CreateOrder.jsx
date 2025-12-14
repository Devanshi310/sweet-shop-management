import { useEffect, useState } from "react";
import API from "../api/api";

export default function CreateOrder() {
  const [sweets, setSweets] = useState([]);
  const [customerName, setCustomerName] = useState("");
  const [cart, setCart] = useState([]);

  useEffect(() => {
    API.get("/sweet")
      .then((res) => setSweets(res.data))
      .catch((err) => console.error(err));
  }, []);

  const addToCart = (sweet) => {
    setCart([
      ...cart,
      { sweet_id: sweet.id, quantity: 1 }
    ]);
  };

  const placeOrder = async () => {
    try {
      const token = localStorage.getItem("token");

      await API.post(
        "/order",
        {
          customer_name: customerName,
          items: cart,
        },
        {
          headers: {
            Authorization: `Bearer ${token}`,
          },
        }
      );

      alert("Order placed successfully!");
      setCart([]);
      setCustomerName("");

    } catch (err) {
      console.error(err);
      alert("Error placing order");
    }
  };

  return (
    <div style={{ padding: "20px" }}>
      <h2>Create Order</h2>

      <input
        placeholder="Customer Name"
        value={customerName}
        onChange={(e) => setCustomerName(e.target.value)}
      />

      <h3>Sweets</h3>
      {sweets.map((s) => (
        <div key={s.id}>
          {s.name} ₹{s.price}
          <button onClick={() => addToCart(s)}>Add</button>
        </div>
      ))}

      <br />
      <button onClick={placeOrder}>Place Order</button>
    </div>
  );
}
