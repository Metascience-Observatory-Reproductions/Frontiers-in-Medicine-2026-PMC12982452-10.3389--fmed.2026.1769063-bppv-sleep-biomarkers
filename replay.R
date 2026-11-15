# Regenerate Table_1.xlsx of PMC12982452 in base R, without Python.
#
# The paper says its analyses used "R software and SPSS Statistics". Ordinary R code does not
# produce this workbook (set.seed(42) scrambles the seed). R can reproduce it only by imitating
# NumPy's legacy RandomState(42) step by step:
#   1. np.random.seed(42) initialises the Mersenne Twister with init_genrand(42); the script
#      computes that state and loads it into .Random.seed.
#   2. R's runif() returns the raw 32-bit outputs scaled by 2^-32. NumPy's random_sample()
#      combines two outputs into one 53-bit double; u53() does the same.
#   3. NumPy's normal() is the polar method with one cached value (gauss() below), gamma(2, 2)
#      is NumPy's legacy Marsaglia-Tsang routine, lognormal is exp(normal).
#
# Run:  Rscript replay.R     (base R only; exits non-zero if any cell fails to reproduce)

d <- read.csv("table_1.csv", colClasses = "character", na.strings = character(0))
N <- 268; TOL <- 1e-9

mul32 <- function(a, x) {          # (a * x) mod 2^32 in exact double arithmetic
  ah <- a %/% 65536; al <- a %% 65536
  ((al * x) %% 2^32 + ((ah * x) %% 65536) * 65536) %% 2^32
}
init_genrand <- function(s) {
  mt <- numeric(624); mt[1] <- s
  for (i in 2:624) {
    x <- mt[i - 1]
    x <- x - x %% 4 + bitwXor(as.integer(x %% 4), as.integer(x %/% 2^30))   # x ^ (x >> 30)
    mt[i] <- (mul32(1812433253, x) + (i - 1)) %% 2^32
  }
  mt
}
RNGkind("Mersenne-Twister", "Inversion", "Rejection")
set.seed(1)
mt <- init_genrand(42)
.Random.seed <- c(.Random.seed[1], 624L, as.integer(ifelse(mt >= 2^31, mt - 2^32, mt)))

u53 <- function(n) {
  y <- round(runif(2 * n) * 2^32)
  a <- y[c(TRUE, FALSE)] %/% 32; b <- y[c(FALSE, TRUE)] %/% 64
  (a * 67108864 + b) / 9007199254740992
}
cache <- NULL
gauss <- function() {
  if (!is.null(cache)) { g <- cache; cache <<- NULL; return(g) }
  repeat {
    x1 <- 2 * u53(1) - 1; x2 <- 2 * u53(1) - 1
    r2 <- x1 * x1 + x2 * x2
    if (r2 < 1 && r2 != 0) break
  }
  f <- sqrt(-2 * log(r2) / r2)
  cache <<- f * x1
  f * x2
}
np_normal <- function(mean, sd, n) mean + sd * vapply(seq_len(n), function(i) gauss(), 0)
std_gamma2 <- function() {          # legacy_standard_gamma(shape = 2): Marsaglia-Tsang
  b <- 2 - 1 / 3; c <- 1 / sqrt(9 * b)
  repeat {
    repeat { X <- gauss(); V <- 1 + c * X; if (V > 0) break }
    V <- V * V * V; U <- u53(1)
    if (U < 1 - 0.0331 * (X * X) * (X * X)) return(b * V)
    if (log(U) < 0.5 * X * X + b * (1 - V + log(V))) return(b * V)
  }
}
np_gamma22 <- function(n) 2 * vapply(seq_len(n), function(i) std_gamma2(), 0)
clip <- function(x, lo, hi) { if (!is.na(lo)) x <- pmax(x, lo); if (!is.na(hi)) x <- pmin(x, hi); x }
nrm <- function(mean, sd, lo, hi) clip(np_normal(mean, sd, N), lo, hi)
lgn <- function(median, sigma) exp(np_normal(log(median), sigma, N))

# --- the generating recipe (same as replay.py) -----------------------------------------------
gen <- list(BPPV = list(), Control = list())
gen$BPPV$Age <- nrm(53.47, 11.26, 18, 85)
gen$BPPV$Sex <- ifelse(u53(N) < 0.29, "Male", "Female")
gen$BPPV$BMI <- nrm(22.84, 3.12, 16, NA)
gen$BPPV$Disease_duration_months <- np_gamma22(N)
gen$BPPV$PSQI <- nrm(8.42, 3.11, 1, NA)
gen$BPPV$DHI <- nrm(46.75, 18.92, 0, NA)
gen$BPPV$Otolin1_ng_ml <- lgn(6.38, 0.35)
gen$BPPV$OC90_ng_ml <- lgn(12.64, 0.40)
gen$Control$Age <- nrm(52.88, 10.94, NA, NA)
gen$Control$Sex <- ifelse(u53(N) < 0.30, "Male", "Female")
gen$Control$BMI <- nrm(23.06, 3.25, 16, NA)
gen$Control$PSQI <- nrm(5.36, 2.42, 0, NA)
gen$Control$Otolin1_ng_ml <- lgn(3.94, 0.30)
gen$Control$OC90_ng_ml <- lgn(7.58, 0.35)

# --- compare with the published workbook -------------------------------------------------------
ok <- 0; tot <- 0
for (g in names(gen)) {
  pub <- d[d$Group == g, ]
  for (col in names(gen[[g]])) {
    if (col == "Sex") hit <- pub[[col]] == gen[[g]][[col]]
    else hit <- abs(as.numeric(pub[[col]]) - gen[[g]][[col]]) <= TOL
    ok <- ok + sum(hit); tot <- tot + length(hit)
  }
}
cat(sprintf("\n%d of %d cells reproduced in R (NumPy's seed-42 stream, rebuilt by hand).\n", ok, tot))
quit(status = if (ok == tot) 0 else 1)
