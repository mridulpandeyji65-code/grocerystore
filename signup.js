import React, { useState } from "react";
import axios from "axios";

function Signup() {
  const [data, setData] = useState({});

  const signup = async () => {
    await axios.post("http://192.168.X.X:5000/signup", data);
    alert("User created");
  };

  return (
    <div>
      <h2>Signup</h2>
      <input placeholder="Name" onChange={(e) => setData({...data, name: e.target.value})}/>
      <input placeholder="Email" onChange={(e) => setData({...data, email: e.target.value})}/>
      <input placeholder="Password" type="password" onChange={(e) => setData({...data, password: e.target.value})}/>
      <button onClick={signup}>Signup</button>
    </div>
  );
}

export default Signup;