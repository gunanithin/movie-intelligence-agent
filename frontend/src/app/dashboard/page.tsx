"use client";

import { useState, useEffect } from "react";
import { auth, messaging } from "@/lib/firebase";
import { onAuthStateChanged, signOut, User } from "firebase/auth";
import { getToken, onMessage } from "firebase/messaging";
import { useRouter } from "next/navigation";

export default function Dashboard() {
  const [user, setUser] = useState<User | null>(null);
  const [interest, setInterest] = useState("");
  const [statusMsg, setStatusMsg] = useState("");
  const [loading, setLoading] = useState(true);
  const router = useRouter();

  useEffect(() => {
    const unsubscribe = onAuthStateChanged(auth, (currentUser) => {
      if (!currentUser) {
        router.push("/");
      } else {
        setUser(currentUser);
        setLoading(false);
      }
    });
    return () => unsubscribe();
  }, [router]);

  const requestNotificationPermission = async () => {
    try {
      const msg = await messaging();
      if (!msg) return;

      const permission = await Notification.requestPermission();
      if (permission === 'granted') {
        console.log('Notification permission granted.');
        // VAPID key is optional if you have it in your Firebase project settings
        // const token = await getToken(msg, { vapidKey: 'YOUR_PUBLIC_VAPID_KEY_HERE' });
        // In this MVP, we just rely on Firebase defaults for getToken
        const token = await getToken(msg);
        console.log("FCM Token:", token);
        
        // Send this token to the backend
        if (user) {
          try {
            const apiUrl = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000";
            await fetch(`${apiUrl}/api/register-token`, {
              method: 'POST',
              headers: { 'Content-Type': 'application/json' },
              body: JSON.stringify({ user_id: user.uid, fcm_token: token })
            });
            console.log("FCM Token saved to backend");
          } catch (e) {
            console.error("Failed to save FCM token to backend", e);
          }
        }
        
        onMessage(msg, (payload) => {
          console.log('Message received. ', payload);
          // Show local notification if in foreground
          new Notification(payload.notification?.title || "New Movie!", {
            body: payload.notification?.body
          });
        });
        
        setStatusMsg("Notifications enabled!");
      } else {
        setStatusMsg("Notification permission denied.");
      }
    } catch (error) {
      console.error("Error requesting notifications:", error);
    }
  };

  const handleAddInterest = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!interest.trim() || !user) return;
    
    setStatusMsg("Adding interest...");
    
    try {
      // Send to FastAPI backend
      const apiUrl = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000";
      const res = await fetch(`${apiUrl}/api/interests`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          user_id: user.uid,
          interest_text: interest
        })
      });
      
      if (res.ok) {
        setStatusMsg("Interest added successfully!");
        setInterest("");
      } else {
        setStatusMsg("Failed to add interest.");
      }
    } catch (err) {
      setStatusMsg("Error connecting to backend.");
    }
  };

  const handleTriggerDiscovery = async () => {
    if (!user) return;
    setStatusMsg("Triggering discovery pipeline...");
    try {
      const apiUrl = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000";
      const res = await fetch(`${apiUrl}/api/trigger-discovery?user_id=${user.uid}`, {
        method: "POST",
      });
      if (res.ok) {
        setStatusMsg("Discovery job started in background!");
      }
    } catch (err) {
      setStatusMsg("Error triggering discovery.");
    }
  };

  if (loading) return <div className="min-h-screen bg-gray-950 text-white flex items-center justify-center">Loading...</div>;

  return (
    <div className="min-h-screen bg-gray-950 text-white">
      <nav className="bg-gray-900 border-b border-gray-800 p-4">
        <div className="max-w-4xl mx-auto flex justify-between items-center">
          <h1 className="text-xl font-bold">Movie Intelligence</h1>
          <div className="flex items-center space-x-4">
            <span className="text-sm text-gray-400">{user?.email}</span>
            <button 
              onClick={() => signOut(auth)}
              className="text-sm bg-gray-800 hover:bg-gray-700 px-3 py-1 rounded"
            >
              Sign Out
            </button>
          </div>
        </div>
      </nav>

      <main className="max-w-4xl mx-auto p-6 mt-8 space-y-8">
        
        {statusMsg && (
          <div className="bg-blue-500/10 border border-blue-500 text-blue-400 p-4 rounded-lg">
            {statusMsg}
          </div>
        )}

        <section className="bg-gray-900 p-6 rounded-xl border border-gray-800 shadow-xl">
          <h2 className="text-2xl font-bold mb-2">Your Interests</h2>
          <p className="text-gray-400 mb-6">Add topics, actors, or specific vibes you love.</p>
          
          <form onSubmit={handleAddInterest} className="flex gap-4">
            <input 
              type="text" 
              value={interest}
              onChange={(e) => setInterest(e.target.value)}
              placeholder="e.g. WWII historical dramas like Dunkirk" 
              className="flex-1 bg-gray-800 border border-gray-700 rounded-lg px-4 py-2 text-white focus:ring-2 focus:ring-blue-500 outline-none"
            />
            <button type="submit" className="bg-blue-600 hover:bg-blue-700 px-6 py-2 rounded-lg font-medium transition-colors">
              Add Interest
            </button>
          </form>
        </section>

        <section className="bg-gray-900 p-6 rounded-xl border border-gray-800 shadow-xl space-y-4">
          <h2 className="text-2xl font-bold">Agent Controls</h2>
          <p className="text-gray-400">Manage your AI agent and notifications.</p>
          
          <div className="flex gap-4">
            <button 
              onClick={requestNotificationPermission}
              className="bg-indigo-600 hover:bg-indigo-700 px-4 py-2 rounded-lg font-medium transition-colors"
            >
              Enable Push Notifications
            </button>

            <button 
              onClick={handleTriggerDiscovery}
              className="bg-emerald-600 hover:bg-emerald-700 px-4 py-2 rounded-lg font-medium transition-colors flex-1"
            >
              Run Discovery Now
            </button>
          </div>
        </section>
      </main>
    </div>
  );
}
