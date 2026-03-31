import React from "react";
import axios from "axios";

function Cart({ cart }) {

  const placeOrder = async () => {
    const token = localStorage.getItem("token");

    const total = cart.reduce((sum, item) => sum + item[2], 0);

    await axios.post("http://192.168.X.X:5000/orders",
      {
        items: cart.map(c => ({ id: c[0], quantity: 1 })),
        total,
        address: "My Address"
      },
      {
        headers: { Authorization: token }
      }
    );

    alert("Order placed!");
  };

  return (
    <div>
      <h2>Cart</h2>
      <button onClick={placeOrder}>Checkout</button>
    </div>
  );
}

export default Cart;