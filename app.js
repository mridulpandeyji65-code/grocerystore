import React, { useEffect, useState } from "react";
import { Text, View, Button, FlatList } from "react-native";
import axios from "axios";

export default function App() {
  const [products, setProducts] = useState([]);
  const [cart, setCart] = useState([]);

  useEffect(() => {
    axios.get("http://192.168.X.X:5000/products")
      .then(res => setProducts(res.data));
  }, []);

  const addToCart = (item) => {
    setCart([...cart, item]);
  };

  return (
    <View style={{ padding: 20 }}>
      <Text>Grocery App</Text>

      <FlatList
        data={products}
        keyExtractor={(item) => item[0].toString()}
        renderItem={({ item }) => (
          <View>
            <Text>{item[1]} - ${item[2]}</Text>
            <Button title="Add" onPress={() => addToCart(item)} />
          </View>
        )}
      />

      <Text>Cart: {cart.length}</Text>
    </View>
  );
}