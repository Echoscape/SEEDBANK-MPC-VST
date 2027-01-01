// Prints every parameter's value and text, for tools/preview.py:   dump_state [Genre=3 ...] > dump.txt
#include "../src/Seedbank.cpp"
int main(int argc, char** argv)
{
    Seedbank g; g.prepare(44100, 128); g.reset(); std::this_thread::sleep_for(std::chrono::milliseconds(60));
    for (int a = 1; a < argc; ++a)
    {
        const std::string s = argv[a]; const size_t e = s.find('=');
        for (int i = 0; i < g.numParams(); ++i) if (g.param(i).name == s.substr(0, e)) g.set(i, (float)std::atof(s.c_str() + e + 1));
        std::this_thread::sleep_for(std::chrono::milliseconds(50));
    }
    for (int i = 0; i < g.numParams(); ++i)
    {
        std::string t; if (!g.formatValue(i, g.get(i), t)) t = g.param(i).display(g.get(i));
        std::printf("P\t%d\t%f\t%s\t%s\t0\t1\n", i, g.getNormalised(i), t.c_str(), g.param(i).name.c_str());
    }
    std::fflush(stdout); _exit(0);
}
