import { BrowserRouter, Routes, Route } from "react-router";
import Landing from "./Landing";
import Oracle from "./Oracle";
import About from "./About";

export default function App() {
  return (
    <BrowserRouter>
      <Routes>
        <Route path="/" element={<Landing />} />
        <Route path="/oracle" element={<Oracle />} />
        <Route path="/about" element={<About />} />
      </Routes>
    </BrowserRouter>
  );
}
