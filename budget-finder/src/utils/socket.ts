import { io } from 'socket.io-client'; 

const URL = process.env.NEXT_PUBLIC_SOCKET_URL || 'http://localhost:5000'; // Default to localhost if not set
export const socket = io(URL, {
  autoConnect: false, 
});