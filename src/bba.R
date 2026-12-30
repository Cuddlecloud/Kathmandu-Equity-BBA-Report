# BBA report. Run from the project root with base R.
options(stringsAsFactors = FALSE, digits = 15)
d <- read.csv("data/processed/private/bba_scores.csv")
stopifnot(nrow(d) == 47L, !anyDuplicated(d$cid))
save_table <- function(name, x) {
  write.csv(x, paste0("results/bba_", name, ".csv"), row.names = FALSE, na = "")
}

# Compute all item statistics on the available responses. No imputation.
items <- read.csv("data/repository/audit_items.csv")$item
scores <- c("FL", "RT", "HB", "SM", "SE", "DP")
describe <- function(code) {
  x <- na.omit(d[[code]])
  count <- if (code %in% items) sum(x >= 4) else NA_integer_
  data.frame(code, n = length(x), mean = mean(x), sd = sd(x),
             endorsed = count, percent = 100 * count / length(x))
}
save_table("descriptive", do.call(rbind, lapply(c(items, scores), describe)))

pairs <- na.omit(d[c("SE3", "DP3")])
binary <- function(x) factor(x >= 4, levels = c(TRUE, FALSE), labels = c("Yes", "No"))
cells <- table(ability = binary(pairs$SE3), practice = binary(pairs$DP3))
save_table("comparison", as.data.frame(cells, responseName = "count"))

# Pairwise complete observations preserve the original outcome comparisons.
association <- function(codes) {
  x <- na.omit(d[codes])
  test <- cor.test(x[[1]], x[[2]], method = "pearson", alternative = "two.sided")
  data.frame(first = codes[1], second = codes[2], n = nrow(x),
             r = unname(test$estimate), p = test$p.value)
}
matrix_rows <- do.call(rbind, combn(scores, 2, FUN = association, simplify = FALSE))
save_table("matrix", matrix_rows)
outcome <- subset(matrix_rows, second == "DP", select = c(first, n, r, p))
names(outcome)[1] <- "code"
save_table("correlations", outcome)

joint <- na.omit(d[c("DP", "FL", "SE")])
fit <- lm(DP ~ FL + SE, data = joint)
stopifnot(nrow(joint) == 44, fit$rank == 3)
s <- summary(fit)
b <- s$coefficients
# The spread of the residuals varies with fitted values. Check the same
# coefficients using HC3 standard errors and the residual t reference.
X <- model.matrix(fit)
weights <- solve(crossprod(X), t(X))
adjusted <- residuals(fit) / (1 - hatvalues(fit))
hc3 <- sqrt(diag(tcrossprod(sweep(weights, 2, adjusted, "*"))))
hc3_p <- 2 * pt(-abs(coef(fit) / hc3), df.residual(fit))
save_table("coefficients", data.frame(term = rownames(b), estimate = b[,1],
                                      se = b[,2], t = b[,3], p = b[,4],
                                      hc3_se = hc3, hc3_p = hc3_p))
f <- s$fstatistic
save_table("model", data.frame(n = nrow(joint), r_squared = s$r.squared,
  adjusted_r_squared = s$adj.r.squared, F_stat = f[1], df1 = f[2], df2 = f[3],
  p = pf(f[1], f[2], f[3], lower.tail = FALSE)))

# Aggregate checks only. Case-level plots remain in the local build directory.
cook <- cooks.distance(fit)
drop_one <- t(vapply(seq_len(nrow(joint)), function(i)
  coef(lm(DP ~ FL + SE, data = joint[-i, ])), numeric(3)))
save_table("diagnostics", data.frame(
  predictor_r = cor(joint$FL, joint$SE), max_cook = max(cook),
  above_4_over_n = sum(cook > 4 / nrow(joint)),
  FL_min = min(drop_one[,2]), FL_max = max(drop_one[,2]),
  SE_min = min(drop_one[,3]), SE_max = max(drop_one[,3])))
dir.create("build/private", recursive = TRUE, showWarnings = FALSE, mode = "0700")
pdf("build/private/bba_diagnostics.pdf", width = 10, height = 8)
par(mfrow = c(2,2))
plot(fit, which = c(1,2,3,4), id.n = 0)
invisible(dev.off())
