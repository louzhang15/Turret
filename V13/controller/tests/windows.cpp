#define main simulate_game
#include "sim.cpp"
extern "C" __declspec(dllexport) int run_test() {return simulate_game();}
