import React, { useEffect, useState } from "react";
import { useNavigate } from "react-router-dom";
import API from "../api/api";

export default function Dashboard() {
  const [sweets, setSweets] = useState([]);
  const navigate = useNavigate();

  // role = "admin" or "user"
  const role = localStorage.getItem("role");

  useEffect(() => {
    API.get("/sweet")
      .then((res) => {
        setSweets(res.data);
      })
      .catch((err) => {
        console.error("Failed to load sweets", err);
      });
  }, []);

  return (
    <div style={{ padding: "20px" }}>
      <h1>Dashboard</h1>

      {/* COMMON (Admin + User) */}
      <button onClick={() => navigate("/order")}>
        Create Order
      </button>

      {/* ADMIN ONLY */}
      {role === "admin" && (
        <>
          <button onClick={() => navigate("/orders")}>
            Order History
          </button>

          <button onClick={() => navigate("/admin/stats")}>
            Admin Stats
          </button>
        </>
      )}

      <hr />

      <h3>Available Sweets</h3>

      {sweets.length === 0 ? (
        <p>No sweets available</p>
      ) : (
        <ul>
          {sweets.map((s) => (
            <li key={s.id}>
              <b>{s.name}</b> — ₹{s.price} (Qty: {s.quantity})
            </li>
          ))}
        </ul>
      )}
    </div>
  );
}
