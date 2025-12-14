import { useEffect, useState } from "react";
import { getSweets, addSweet, deleteSweet } from "../api/sweets";

function Sweets() {
  const [sweets, setSweets] = useState([]);
  const [name, setName] = useState("");
  const [price, setPrice] = useState("");

  const loadSweets = async () => {
    const res = await getSweets();
    setSweets(res.data);
  };

  useEffect(() => {
    loadSweets();
  }, []);

  const handleAdd = async () => {
    await addSweet({
      name,
      category: "General",
      price: Number(price),
      quantity: 10,
    });

    setName("");
    setPrice("");
    loadSweets();
  };

  const handleDelete = async (id) => {
    await deleteSweet(id);
    loadSweets();
  };

  return (
    <div>
      <h2>Sweets</h2>

      <input placeholder="Name" value={name} onChange={e => setName(e.target.value)} />
      <input placeholder="Price" value={price} onChange={e => setPrice(e.target.value)} />
      <button onClick={handleAdd}>Add Sweet</button>

      <ul>
        {sweets.map(s => (
          <li key={s.id}>
            {s.name} - ₹{s.price}
            <button onClick={() => handleDelete(s.id)}>❌</button>
          </li>
        ))}
      </ul>
    </div>
  );
}

export default Sweets;
