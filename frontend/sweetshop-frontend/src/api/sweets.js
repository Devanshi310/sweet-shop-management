import API from "./api";

export const getSweets = () => API.get("/sweet");

export const addSweet = (data) => API.post("/sweet", data);

export const deleteSweet = (id) => API.delete(`/sweet/${id}`);
