import API from "./api";

export const createOrder = (data) => API.post("/order", data);

export const getOrderDetails = (id) => API.get(`/order/${id}`);

export const downloadInvoice = (id) =>
  API.get(`/order/${id}/invoice`, { responseType: "blob" });