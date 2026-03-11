import { useEffect, useState } from 'react';
import { useNavigate } from 'react-router-dom';
import axios from 'axios';

export default function Account({ onLogout }) {
  const navigate = useNavigate();
  const [username, setUsername] = useState('');
  const [isAdmin, setIsAdmin] = useState(false);

  useEffect(() => {
    const storedUsername = localStorage.getItem('username');
    if (!storedUsername) {
      navigate('/');
      return;
    }

    const fetchUser = async () => {
      try {
        const res = await axios.get('http://10.2.2.50:8000/me', {
          headers: {
            'X-User': storedUsername,
          },
        });
        setUsername(res.data.username);
        setIsAdmin(res.data.is_admin);
      } catch (err) {
        console.error('Error fetching user info:', err);
        navigate('/');
      }
    };

    fetchUser();
  }, [navigate]);

  const handleLogout = () => {
    if (onLogout) onLogout();
    localStorage.removeItem('username');
    navigate('/');
  };

  return (
    <div className="max-w-2xl p-6 bg-white rounded-2xl shadow">
      <h2 className="text-xl font-bold mb-4">Account</h2>

      <div className="mb-6 text-gray-800 text-lg">
        <p>
          <span className={`font-medium ${isAdmin ? 'text-green-500' : 'text-black'}`}>
            {isAdmin ? 'Admin:' : 'User:'}
          </span>
          <span className="block">{username}</span>
        </p>
        {isAdmin && (
          <div className="mt-2 text-green-600 text-base">
            <p>You are able to read, use and delete</p>
            <p>short URLs of every user.</p>
          </div>
        )}
      </div>

      <button
        onClick={handleLogout}
        className="bg-red-600 text-white px-4 py-2 rounded hover:bg-red-700"
      >
        Log Out
      </button>
    </div>
  );
}