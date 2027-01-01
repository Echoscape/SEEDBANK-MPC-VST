// Loads a built Seedbank library the way the MPC does and checks when it makes sound, what one tap does, and that old projects open.
//   transport_test <new seedbank.so> [<1.0 seedbank.so>]
#include "mpc_plugin.h"
#include <dlfcn.h>
#include <unistd.h>
#include <cstdio>
using Main = AEffect* (*)(audioMasterCallback);
struct Host { VstTimeInfo t{}; double ppq = 0; bool playing = false, sendPpq = true; std::atomic<int> automates{0}; std::atomic<bool> inAudio{false}, badThread{false}; } H;
static VstIntPtr cb(AEffect*, VstInt32 op, VstInt32, VstIntPtr, void*, float)
{
    if (op == audioMasterVersion) return 2400;
    if (op == audioMasterAutomate) { ++H.automates; }
    if (op == audioMasterGetTime)
    {
        H.t.sampleRate = 44100; H.t.tempo = 120; H.t.ppqPos = H.sendPpq ? H.ppq : 0;
        H.t.flags = kVstTempoValid | (H.sendPpq ? kVstPpqPosValid : 0) | (H.playing ? kVstTransportPlaying : 0);
        return (VstIntPtr)&H.t;
    }
    return 0;
}
struct Plug
{
    AEffect* e; 
    explicit Plug(const char* so) { void* h = dlopen(so, RTLD_NOW | RTLD_LOCAL); if (!h) { std::puts(dlerror()); _exit(2); } e = ((Main)dlsym(h, "VSTPluginMain"))(&cb);
        d(effOpen); d(effSetSampleRate, 0, 0, nullptr, 44100); d(effSetBlockSize, 0, 128); d(effMainsChanged, 0, 1); }
    VstIntPtr d(int op, int i = 0, VstIntPtr v = 0, void* p = nullptr, float o = 0) { return e->dispatcher(e, op, i, v, p, o); }
    std::string name(int i) { char t[256] = {}; d(effGetParamName, i, 0, t); return t; }
    std::string text(int i) { char t[256] = {}; d(effGetParamDisplay, i, 0, t); return t; }
    int find(const std::string& n) { for (int i = 0; i < e->numParams; ++i) if (name(i) == n) return i; std::printf("no parameter %s\n", n.c_str()); _exit(2); }
    float get(const char* n) { return e->getParameter(e, find(n)); }
    void set(const char* n, float v) { e->setParameter(e, find(n), v); }
    void note(bool on, int n) { VstMidiEvent m{}; m.type = kVstMidiType; m.byteSize = sizeof m; m.midiData[0] = (char)(on ? 0x90 : 0x80); m.midiData[1] = (char)n; m.midiData[2] = 100;
        VstEvents ev{}; ev.numEvents = 1; ev.events[0] = (VstEvent*)&m; d(effProcessEvents, 0, 0, &ev); }
    // seconds of audio; returns the loudest sample in dB, optionally only of the last part
    double run(double sec, double from = 0, std::vector<float>* keep = nullptr)
    {
        float l[128], r[128]; float* out[2] = { l, r }; float* in[2] = { l, r }; double pk = 0; const int n = (int)(sec * 44100 / 128);
        for (int b = 0; b < n; ++b)
        {
            e->processReplacing(e, in, out, 128);
            if (H.playing) H.ppq += 128 * 2.0 / 44100;
            for (int i = 0; i < 128; ++i) { if (b * 128 >= from * 44100) pk = std::max(pk, (double)std::max(std::fabs(l[i]), std::fabs(r[i]))); if (keep) keep->push_back(l[i]); }
        }
        return 20 * std::log10(pk + 1e-9);
    }
    std::vector<uint8_t> save() { void* p = nullptr; const VstIntPtr n = d(effGetChunk, 0, 0, &p); return std::vector<uint8_t>((uint8_t*)p, (uint8_t*)p + n); }
    void load(std::vector<uint8_t> c) { d(effSetChunk, 0, (VstIntPtr)c.size(), c.data()); usleep(700000); }
};
// SLOW=8 waits longer, for the ARM emulator
static const int slow = std::getenv("SLOW") ? std::atoi(std::getenv("SLOW")) : 1;
static int bad = 0;
static void check(bool ok, const char* what, double v) { std::printf("%s  %-62s %.1f\n", ok ? "ok  " : "FAIL", what, v); bad += !ok; }
int main(int argc, char** argv)
{
    Plug p(argv[1]); double v;
    usleep(200000);
    v = p.run(4);                                           check(v < -90, "loaded, MPC stopped: silent (dB)", v);
    H.playing = true; v = p.run(4);                         check(v > -30, "MPC plays: sound", v);
    H.playing = false; p.run(0.5); 
    v = p.run(6, 5);                                        check(v < -50, "MPC stopped: faded out after 5 s", v);
    H.playing = true; H.ppq = 0; v = p.run(3);              check(v > -30, "MPC plays again: sound", v);
    H.playing = false; p.run(8);
    p.note(true, 60); v = p.run(2);                         check(v > -30, "MPC stopped, pad held: preview", v);
    p.note(false, 60); p.run(0.5); v = p.run(6, 5);         check(v < -50, "pad let go: faded out after 5 s", v);
    p.note(true, 60); H.playing = true; p.run(2); H.playing = false; p.run(0.5); v = p.run(6, 5);
                                                            check(v < -50, "pad still down when the MPC stops: also stops", v);
    p.note(false, 60);
    H.playing = true; H.sendPpq = false; v = p.run(3);      check(v > -30, "MPC plays without sending its position: sound", v); H.playing = false; H.sendPpq = true; p.run(8);
    p.set("Run", 0); v = p.run(2);                          check(v > -30, "set to play all the time: sound", v);
    p.set("Run", 1); v = p.run(8, 7);                       check(v < -50, "set to pad hold: silent", v);
    // one tap = two presses, 30-140 ms apart
    const int seed = p.find("Seed"); auto tap = [&](const char* n) { p.set(n, 1); usleep(90000); p.set(n, 1); usleep(600000 * slow); };
    std::vector<std::string> s; s.push_back(p.text(seed)); H.automates = 0;
    for (int i = 0; i < 3; ++i) { p.set("Roll", 1); usleep(700000 * slow); s.push_back(p.text(seed)); }
    check(H.automates > 10, "a roll tells the MPC what changed (calls)", H.automates);
    tap("Prev"); check(p.text(seed) == s[2], "one tap on PREVIOUS goes back one idea", 0);
    tap("Next"); check(p.text(seed) == s[3], "one tap on NEXT goes forward one idea", 0);
    tap("Roll"); tap("Prev"); check(p.text(seed) == s[3], "one tap on ROLL makes one idea", 0);
    check(p.get("Roll") == 0 && p.get("Prev") == 0, "buttons spring back", 0);
    if (argc > 2)
    {
        Plug o(argv[2]); usleep(200000); o.set("Genre", 6 / 11.0f); usleep(800000); o.set("Bass Level", 0.3f); o.set("Lead Mute", 1); usleep(50000);
        auto c = o.save(); Plug n(argv[1]), o2(argv[2]); n.load(c); o2.load(c); double d = 0; int diff = 0;
        for (int i = 0; i < 74; ++i) { if (std::fabs(n.e->getParameter(n.e, i) - o2.e->getParameter(o2.e, i)) > 1e-5 && n.name(i).find("Info") == std::string::npos && n.name(i) != "Idea" && n.name(i) != "Seed") { ++diff; std::printf("   differs: %s\n", n.name(i).c_str()); } }
        check(diff == 0, "1.0 project: settings that differ", diff);
        check(n.text(n.find("Idea")) == o2.text(o2.find("Idea")) && n.text(n.find("Chord Info")) == o2.text(o2.find("Chord Info")), "1.0 project: same idea", 0);
        std::vector<float> a, b; H.playing = true; H.ppq = 0; n.run(8, 0, &a); H.ppq = 0; o2.run(8, 0, &b);
        for (size_t i = 0; i < a.size(); ++i) d = std::max(d, (double)std::fabs(a[i] - b[i]));
        check(d < 1e-6, "1.0 project: largest difference in the sound (dB)", 20 * std::log10(d + 1e-9));
    }
    std::printf("%d failed\n", bad); std::fflush(stdout); _exit(bad != 0);
}
