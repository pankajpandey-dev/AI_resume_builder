import { useState } from "react";
import { useNavigate } from "react-router-dom";
import axios from "../api/axios";

const LoginPage = () => {
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const navigate = useNavigate();

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    try {
      const response = await axios.post("/login", { email, password });
      if (response.status === 200) {
        navigate("/dashboard");
      }
    } catch (error) {
      console.error("Login failed", error);
    }
  };

  return (
    <div className="min-h-screen flex items-center justify-center bg-gradient-to-r from-purple-600 via-pink-600 to-red-600">
      <form
        onSubmit={handleSubmit}
        className="bg-white p-10 rounded-3xl shadow-2xl w-full max-w-md"
      >
        <h2 className="text-4xl font-extrabold mb-8 text-center text-gray-900">
          Welcome Back
        </h2>
        <div className="mb-6">
          <label
            htmlFor="email"
            className="block text-gray-800 font-semibold mb-3"
          >
            Email Address
          </label>
          <input
            type="email"
            id="email"
            value={email}
            onChange={(e) => setEmail(e.target.value)}
            className="w-full px-5 py-3 border border-gray-300 rounded-xl focus:outline-none focus:ring-4 focus:ring-pink-400 transition"
            placeholder="you@example.com"
            required
          />
        </div>
        <div className="mb-8">
          <label
            htmlFor="password"
            className="block text-gray-800 font-semibold mb-3"
          >
            Password
          </label>
          <input
            type="password"
            id="password"
            value={password}
            onChange={(e) => setPassword(e.target.value)}
            className="w-full px-5 py-3 border border-gray-300 rounded-xl focus:outline-none focus:ring-4 focus:ring-pink-400 transition"
            placeholder="Enter your password"
            required
          />
        </div>
        <button
          type="submit"
          className="w-full bg-pink-600 text-white py-3 rounded-xl hover:bg-pink-700 transition duration-300 shadow-lg"
        >
          Sign In
        </button>
      </form>
    </div>
  );
};

export default LoginPage;
