import { Routes, Route, Navigate } from "react-router-dom";
import Login from "./pages/Login";
import Dashboard from "./pages/Dashboard";
import CreateOrder from "./pages/CreateOrder";
import OrderHistory from "./pages/OrderHistory";
import OrderDetails from "./pages/OrderDetails";
import AdminStats from "./pages/AdminStats";
import MyOrders from "./pages/MyOrders";

function App() {
  const token = localStorage.getItem("token");
  const role = localStorage.getItem("role");

  // Protect routes
  const Protected = ({ children }) => {
    return token ? children : <Navigate to="/login" />;
  };

  // Admin only
  const AdminOnly = ({ children }) => {
    return token && role === "admin"
      ? children
      : <Navigate to="/" />;
  };

  return (
    <Routes>
      {/* Public */}
      <Route path="/login" element={<Login />} />

      {/* User protected */}
      <Route
        path="/"
        element={
          <Protected>
            <Dashboard />
          </Protected>
        }
      />

      <Route
        path="/order"
        element={
          <Protected>
            <CreateOrder />
          </Protected>
        }
      />

<Route
  path="/my-orders"
  element={token ? <MyOrders /> : <Navigate to="/login" />}
/>

      {/* Admin only */}
      <Route
        path="/orders"
        element={
          <AdminOnly>
            <OrderHistory />
          </AdminOnly>
        }
      />

      <Route
        path="/orders/:id"
        element={
          <AdminOnly>
            <OrderDetails />
          </AdminOnly>
        }
      />

      <Route
        path="/admin/stats"
        element={
          <AdminOnly>
            <AdminStats />
          </AdminOnly>
        }
      />

      {/* Fallback */}
      <Route path="*" element={<Navigate to="/" />} />
    </Routes>
  );
}

export default App;
