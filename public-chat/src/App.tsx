import { useState, useEffect, useRef } from "react";
import ReactMarkdown from "react-markdown";
import {
  Card,
  CardContent,
  CardHeader,
  CardTitle,
  CardFooter,
} from "@/components/ui/card";
import { Input } from "@/components/ui/input";
import { Button } from "@/components/ui/button";
import { ScrollArea } from "@/components/ui/scroll-area";
import { Loader2 } from "lucide-react";

type Message = {
  id: string;
  text: string;
  sender: "user" | "bot";
  isError?: boolean;
};

const CHATBOT_URL =
  import.meta.env.VITE_CHATBOT_URL || "http://localhost:8001/chat";

export default function App() {
  const [session, setSession] = useState<{
    id: string | null;
    leadId: string | null;
  }>({
    id: sessionStorage.getItem("chat_session_id"),
    leadId: sessionStorage.getItem("chat_lead_id"),
  });

  const [name, setName] = useState("");
  const [phone, setPhone] = useState("");
  const [isRegistering, setIsRegistering] = useState(false);
  const [registrationError, setRegistrationError] = useState("");

  const [messages, setMessages] = useState<Message[]>(() => {
    const saved = sessionStorage.getItem("chat_messages");
    if (saved) {
      try {
        return JSON.parse(saved);
      } catch (e) {
        return [];
      }
    }
    return [];
  });
  const [input, setInput] = useState("");
  const [isTyping, setIsTyping] = useState(false);

  const scrollRef = useRef<HTMLDivElement>(null);

  useEffect(() => {
    if (scrollRef.current) {
      scrollRef.current.scrollIntoView({ behavior: "smooth" });
    }
    sessionStorage.setItem("chat_messages", JSON.stringify(messages));
  }, [messages, isTyping]);

  const handleRegister = async (e: React.FormEvent) => {
    e.preventDefault();
    setRegistrationError("");

    const phoneRegex = /^\+?[0-9]{10,15}$/;
    if (!name.trim()) {
      setRegistrationError("Name is required");
      return;
    }
    if (!phoneRegex.test(phone)) {
      setRegistrationError("Enter a valid phone number");
      return;
    }

    setIsRegistering(true);

    try {
      const res = await fetch(CHATBOT_URL, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          message: `My name is ${name} and my phone number is ${phone}. Please assist me.`,
        }),
      });

      if (!res.ok) {
        if (res.status === 429) {
          const errData = await res.json().catch(() => ({}));
          throw new Error(
            errData.detail || "API key limit reached. Please try again later.",
          );
        }
        throw new Error("Failed to start chat");
      }

      const data = await res.json();

      sessionStorage.setItem("chat_session_id", data.session_id);
      if (data.lead_id) sessionStorage.setItem("chat_lead_id", data.lead_id);

      setSession({ id: data.session_id, leadId: data.lead_id });
      setMessages([
        {
          id: "1",
          text:
            data.reply || `Hi ${name}, how can I help you find a home today?`,
          sender: "bot",
        },
      ]);
    } catch (err: any) {
      setRegistrationError(err.message || "Something went wrong");
    } finally {
      setIsRegistering(false);
    }
  };

  const sendMessage = async () => {
    if (!input.trim() || isTyping) return;
    const userMsg = input;
    setInput("");
    setMessages((prev) => [
      ...prev,
      { id: Date.now().toString(), text: userMsg, sender: "user" },
    ]);
    setIsTyping(true);

    try {
      const res = await fetch(CHATBOT_URL, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          message: userMsg,
          session_id: session.id,
        }),
      });
      if (!res.ok) {
        if (res.status === 429) {
          const errData = await res.json().catch(() => ({}));
          throw new Error(
            errData.detail || "API key limit reached. Please try again later.",
          );
        }
        throw new Error("Failed to send message");
      }

      const data = await res.json();
      setMessages((prev) => [
        ...prev,
        { id: Date.now().toString(), text: data.reply, sender: "bot" },
      ]);
    } catch (err: any) {
      setMessages((prev) => [
        ...prev,
        {
          id: Date.now().toString(),
          text:
            err.message === "Failed to send message"
              ? "Sorry, I encountered an error. Please try again."
              : err.message,
          sender: "bot",
          isError: true,
        },
      ]);
    } finally {
      setIsTyping(false);
    }
  };

  if (!session.id) {
    return (
      <div className="min-h-screen bg-slate-50 flex items-center justify-center p-4 selection:bg-slate-200">
        <Card className="w-full max-w-md shadow-sm border border-slate-200 bg-white rounded-2xl overflow-hidden">
          <CardHeader className="text-center space-y-3 pb-6 pt-10 px-8">
            <CardTitle className="text-2xl font-semibold tracking-tight text-slate-900">
              Welcome to Homie
            </CardTitle>
            <p className="text-sm text-slate-500 font-medium">
              Please enter your details to begin
            </p>
          </CardHeader>
          <CardContent className="px-8 pb-10">
            <form onSubmit={handleRegister} className="space-y-6">
              <div className="space-y-2">
                <label className="text-sm font-medium text-slate-700">
                  Full Name
                </label>
                <Input
                  placeholder="e.g. Jane Doe"
                  value={name}
                  onChange={(e) => setName(e.target.value)}
                  disabled={isRegistering}
                  className="bg-slate-50/50 border-slate-200 focus-visible:ring-slate-400 h-11 rounded-lg"
                />
              </div>
              <div className="space-y-2">
                <label className="text-sm font-medium text-slate-700">
                  Phone Number
                </label>
                <Input
                  placeholder="+91 98765 43210"
                  value={phone}
                  onChange={(e) => setPhone(e.target.value)}
                  disabled={isRegistering}
                  className="bg-slate-50/50 border-slate-200 focus-visible:ring-slate-400 h-11 rounded-lg"
                />
              </div>
              {registrationError && (
                <div className="p-3 bg-red-50 text-red-600 text-sm rounded-lg border border-red-100 flex items-center font-medium">
                  {registrationError}
                </div>
              )}
              <Button
                type="submit"
                className="w-full h-11 bg-primary hover:bg-primary/80 text-white font-medium text-sm rounded-lg transition-colors"
                disabled={isRegistering}
              >
                {isRegistering ? (
                  <Loader2 className="animate-spin w-4 h-4 mr-2" />
                ) : null}
                Start Chatting
              </Button>
            </form>
          </CardContent>
        </Card>
      </div>
    );
  }

  return (
    <div className="min-h-screen bg-slate-50 flex items-center justify-center p-0 md:p-6 selection:bg-slate-200">
      <Card className="w-full max-w-2xl h-[100vh] md:h-[85vh] flex flex-col shadow-sm border-0 md:border md:border-slate-200 bg-white rounded-none md:rounded-2xl overflow-hidden">
        <CardHeader className="flex bg-white border-b border-slate-100 py-4 px-6 flex-row items-center justify-between space-y-0 shrink-0">
          <div>
            <CardTitle className="text-lg font-semibold text-slate-900 tracking-tight">
              Homie
            </CardTitle>
            <p className="text-xs text-slate-500 font-medium mt-0.5">
              Real Estate Assistant
            </p>
          </div>
          <Button
            variant="default"
            size="sm"
            className="text-xs font-medium"
            onClick={() => {
              sessionStorage.clear();
              window.location.reload();
            }}
          >
            End Chat
          </Button>
        </CardHeader>

        <CardContent className="flex-1 p-0 overflow-hidden relative bg-slate-50/30">
          <ScrollArea className="h-full px-4 sm:px-6 py-6">
            <div className="space-y-6 max-w-full overflow-hidden pb-4">
              {messages.length === 0 && (
                <div className="text-center text-slate-400 mt-20 flex flex-col items-center gap-3">
                  <p className="font-medium text-sm">
                    How can we help you today?
                  </p>
                </div>
              )}
              {messages.map((msg) => (
                <div
                  key={msg.id}
                  className={`flex max-w-[85%] ${msg.sender === "user" ? "ml-auto justify-end" : "mr-auto"}`}
                >
                  <div
                    className={`px-5 py-3.5 rounded-2xl text-[15px] whitespace-pre-wrap leading-relaxed ${
                      msg.sender === "user"
                        ? "bg-primary text-white rounded-br-sm"
                        : msg.isError
                          ? "bg-red-50 text-red-700 border border-red-100 rounded-bl-sm"
                          : "bg-white border border-slate-200 text-slate-700 rounded-bl-sm shadow-sm"
                    } [&>p]:mb-2 [&>p:last-child]:mb-0 [&_strong]:font-semibold [&_ul]:list-disc [&_ul]:pl-5 [&_li]:mb-1`}
                  >
                    <ReactMarkdown>{msg.text}</ReactMarkdown>
                  </div>
                </div>
              ))}
              {isTyping && (
                <div className="flex max-w-[85%] mr-auto animate-in fade-in duration-300">
                  <div className="px-5 py-4 rounded-2xl bg-white border border-slate-200 rounded-bl-sm flex items-center gap-1.5 shadow-sm">
                    <span className="w-1.5 h-1.5 bg-slate-400 rounded-full animate-bounce [animation-delay:-0.3s]"></span>
                    <span className="w-1.5 h-1.5 bg-slate-400 rounded-full animate-bounce [animation-delay:-0.15s]"></span>
                    <span className="w-1.5 h-1.5 bg-slate-400 rounded-full animate-bounce"></span>
                  </div>
                </div>
              )}
              <div ref={scrollRef} />
            </div>
          </ScrollArea>
        </CardContent>

        <CardFooter className="p-4 bg-white border-t border-slate-100 shrink-0">
          <form
            onSubmit={(e) => {
              e.preventDefault();
              sendMessage();
            }}
            className="flex w-full items-center gap-3"
          >
            <Input
              placeholder="Type your message..."
              value={input}
              onChange={(e) => setInput(e.target.value)}
              className="flex-1 bg-slate-50 border-slate-200 focus-visible:ring-slate-400 rounded-xl px-4 h-12 text-[15px] transition-colors"
              disabled={isTyping}
            />
            <Button
              type="submit"
              disabled={!input.trim() || isTyping}
              className="rounded-xl bg-primary hover:bg-primary/80 shrink-0 h-12 px-6 font-medium text-sm transition-colors disabled:opacity-50"
            >
              Send
            </Button>
          </form>
        </CardFooter>
      </Card>
    </div>
  );
}
