import React, { useEffect, useState } from "react";
import axios from "axios";

function Home() {
  const [products, setProducts] = useState([]);
  const [cart, setCart] = useState([]);

  useEffect(() => {
    axios.get("http://192.168.X.X:5000/products")
      .then(res => setProducts(res.data));
  }, []);

  const addToCart = (p) => {
    setCart([...cart, {...p, quantity: 1}]);
  };

  return (
    <div>
      <h2>Products</h2>

      {products.map(p => (
        <div key={p[0]}>
          <h3>{p[1]}</h3>
          <p>${p[2]}</p>
          <button onClick={() => addToCart(p)}>Add</button>
        </div>
      ))}

      <h2>Cart: {cart.length}</h2>
      <a href="/cart">Go to Cart</a>
    </div>
  );
}

export default Home;