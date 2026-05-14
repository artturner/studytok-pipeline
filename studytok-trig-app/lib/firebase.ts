import { initializeApp, getApps } from 'firebase/app';
import { getDatabase } from 'firebase/database';

const firebaseConfig = {
  apiKey: "AIzaSyBTT0MSHHSpDVTePTBnX7SsIXhvkxkz4GQ",
  authDomain: "quizforge-936f1.firebaseapp.com",
  databaseURL: "https://quizforge-936f1-default-rtdb.firebaseio.com",
  projectId: "quizforge-936f1",
  storageBucket: "quizforge-936f1.firebasestorage.app",
  messagingSenderId: "1058084792118",
  appId: "1:1058084792118:web:8d3660c3e931592a5d3597",
};

// Avoid re-initializing on hot reload
const app = getApps().length === 0 ? initializeApp(firebaseConfig) : getApps()[0];
export const db = getDatabase(app);
