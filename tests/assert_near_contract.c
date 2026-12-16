#include "test_runner.h"

int g_tests_run;
int g_tests_passed;
int g_tests_failed;

static bool nonfinite_actual_fails(void) {
  TEST_ASSERT_NEAR(NAN, 1.0f, 0.01f);
  return true;
}

static bool nonfinite_expected_fails(void) {
  TEST_ASSERT_NEAR(1.0f, NAN, 0.01f);
  return true;
}

static bool finite_values_pass(void) {
  TEST_ASSERT_NEAR(1.0f, 1.001f, 0.01f);
  return true;
}

int main(void) {
  const bool bad_actual = nonfinite_actual_fails();
  const bool bad_expected = nonfinite_expected_fails();
  const bool good = finite_values_pass();
  if (bad_actual || bad_expected || !good || g_tests_run != 3 ||
      g_tests_failed != 2 || g_tests_passed != 1) {
    fputs("TEST_ASSERT_NEAR must reject NaNs and accept nearby finite values\n", stderr);
    return 1;
  }
  return 0;
}
