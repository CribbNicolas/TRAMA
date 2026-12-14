function factorial(n) {
  let result = 1;
  let x = n;
  while (x > 1) {
    result = result * x;
    x--;
  }
  return result;
}
