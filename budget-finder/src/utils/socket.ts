import { io } from 'socket.io-client';

const URL = process.env.NEXT_PUBLIC_SOCKET_URL || 'http://localhost:5000'; // Update to match your backend
export const socket = io(URL, {
  autoConnect: false,
});