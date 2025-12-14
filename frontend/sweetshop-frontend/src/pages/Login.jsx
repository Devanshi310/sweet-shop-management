import { useState } from "react";
import { useNavigate } from "react-router-dom";
import API from "../api/api";

function Login() {
  const [username, setUsername] = useState("");
  const [password, setPassword] = useState("");
  const [error, setError] = useState("");
  const navigate = useNavigate();

  const handleLogin = async (e) => {
    e.preventDefault();
    setError("");

    try {
      // 1️⃣ Login request
      const res = await API.post("/login", {
        username,
        password,
      });

      const token = res.data.access_token;

      // 2️⃣ Save token
      localStorage.setItem("token", token);

      // 3️⃣ Get profile to fetch role
      const profileRes = await API.get("/profile", {
        headers: {
          Authorization: `Bearer ${token}`,
        },
      });

      // 4️⃣ Save role
      localStorage.setItem("role", profileRes.data.role);

      alert("Login successful!");

      // 5️⃣ Redirect to dashboard
      navigate("/");

    } catch (err) {
      setError("Invalid username or password");
    }
  };

  return (
    <div style={{ width: "300px", margin: "100px auto" }}>
      <h2>Login</h2>

      <form onSubmit={handleLogin}>
        <input
          type="text"
          placeholder="Username"
          value={username}
          onChange={(e) => setUsername(e.target.value)}
          required
        />
        <br /><br />

        <input
          type="password"
          placeholder="Password"
          value={password}
          onChange={(e) => setPassword(e.target.value)}
          required
        />
        <br /><br />

        <button type="submit">Login</button>
      </form>

      {error && <p style={{ color: "red" }}>{error}</p>}
    </div>
  );
}

export default Login;
