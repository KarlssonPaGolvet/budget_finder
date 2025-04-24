'use client';

import React from 'react';
import Link from 'next/link';
import { useRouter } from 'next/navigation';
import { deleteUser } from '@/utils/api';;

export default function NavbarSignedIn() {
    const router = useRouter();

    const handleSignOut = async () => {
        const token = localStorage.getItem('token');
        if (!token) {
            alert('No user is logged in.');
            return;
        }
    
        try {
            await deleteUser(token);
            localStorage.removeItem('token');
            router.push('/signin');
        } catch (err: any) {
            console.error('Sign-out failed:', err);
            alert('Sign-out failed: ' + err.message);
        }
    };
    return (
        <header className="w-full px-6 py-4 flex justify-between items-center bg-white shadow-md">
        <h1 className="text-2xl font-bold text-yellow-400" style={{ textShadow: "1px 1px 0 black, -1px -1px 0 black, 1px -1px 0 black, -1px 1px 0 black, 0px 1px 0 black, 1px 0px 0 black, 0px -1px 0 black, -1px 0px 0 black" }}>
        Budget Finder
        </h1>
        <nav className="space-x-4">
            <Link href="/" className="text-gray-700 hover:text-yellow-400">Home</Link>
            <Link href="/profile" className="text-gray-700 hover:text-yellow-400">Profile</Link>
            <button
                onClick={handleSignOut}
                className="text-gray-700 hover:text-yellow-400"
            >
                Sign out
            </button>
        </nav>
        </header>
    );
}
