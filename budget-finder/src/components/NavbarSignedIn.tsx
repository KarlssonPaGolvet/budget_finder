'use client'; // Enables use of client-side features like useRouter and sessionStorage

import React from 'react';
import Link from 'next/link';
import { useRouter } from 'next/navigation';
import { signOut } from '@/utils/api';

// NavbarSignedIn component displays a header with navigation links and a sign-out button for logged-in users
export default function NavbarSignedIn() {
    const router = useRouter(); // Router for client-side navigation

    // Handles sign-out logic
    const handleSignOut = async () => {
        const token = sessionStorage.getItem('token');
        if (!token) {
            alert('No user is logged in.');
            return;
        }

        try {
            // Call backend to delete session, then clear sessionStorage and redirect to sign-in page
            await signOut(token);
            sessionStorage.removeItem('token');
            router.push('/signin');
        } catch (err: any) {
            console.error('Sign-out failed:', err);
            alert('Sign-out failed: ' + err.message);
        }
    };

    return (
        // Header container with padding, layout, background, and shadow styling
        <header className="w-full px-6 py-4 flex justify-between items-center bg-white shadow-md">
            
            {/* App title with bold yellow text and black drop shadow for contrast */}
            <h1
                className="text-2xl font-bold text-yellow-400"
                style={{
                    textShadow:
                        "1px 1px 0 black, -1px -1px 0 black, 1px -1px 0 black, -1px 1px 0 black, 0px 1px 0 black, 1px 0px 0 black, 0px -1px 0 black, -1px 0px 0 black"
                }}
            >
                Budget Finder
            </h1>

            {/* Navigation links for signed-in users */}
            <nav className="space-x-4">
                <Link href="/" className="text-gray-700 hover:text-yellow-400">Home</Link>
                <Link href="/profile" className="text-gray-700 hover:text-yellow-400">Profile</Link>
                
                {/* Sign out button triggers signOut handler */}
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
