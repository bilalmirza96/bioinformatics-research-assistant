# Offline verification from the repository root. Never installs or updates packages.
expected <- read.csv("tools/validation-R46.csv", colClasses = "character")
installed <- installed.packages()
actual <- installed[match(expected$Package, installed[, "Package"]), "Version"]
missing <- expected$Package[is.na(actual)]
changed <- expected$Package[!is.na(actual) & actual != expected$Version]
if (length(changed)) {
    message("Versions differ from the tested environment for ", paste(changed, collapse = ", "))
}
if (length(missing)) {
    stop("Missing R dependencies for the full validation suite including ",
         paste(missing, collapse = ", "), call. = FALSE)
}
for (package in c("slingshot", "tradeSeq")) {
    if (!requireNamespace(package, quietly = TRUE)) {
        stop("Cannot load ", package, " with this R library", call. = FALSE)
    }
}
message("Loaded both trajectory packages and found all ", nrow(expected), " dependencies")
