import React from 'react';
import { createRoot } from 'react-dom/client';
import './styles/variables.css';
import './styles/global.css';
import './styles/sections.css';
import App from './App.jsx';

const rootEl = document.getElementById('root');

createRoot(rootEl).render(
  <React.StrictMode>
    <App />
  </React.StrictMode>
);
