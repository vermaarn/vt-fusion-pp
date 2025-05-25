# imports
library(tidyverse)
library(ggplot2)
library(usmap)
library(ggh4x)
library(cowplot)
library(colorspace)
library(colorblindr)
library(plotly)

# Parameters of Visualizations
map_asp_ratio <- 11/16
bar_asp_ratio <- 16/16
line_asp_ratio <- 10/16
scatter_asp_ratio <- 9/16
x_label_size <- 12
y_label_size <- 12
month_labels <- c("Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec")
week_labels <- c("Mon","Tue","Wed","Thu","Fri","Sat","Sun")


#
#
# ## Scatterplot (no color encoding)
# Q: Within each city, is there a positive relationship between salary and average daily working hours? \
# A. Yes \
# B. No \
# C. Cannot be inferred / Inadequate Information *
#

set.seed(123)
x_values <- as.double(seq(from=1, to=12, by=0.04))
transform <- function (x) {
  if (x < 2) {
    return (runif(1, min = 350, max = 1100))
  } else if (x < 4) {
    return (runif(1, min = 200, max = 1000))
  } else if (x < 6) {
    return (runif(1, min = 80, max = 900))
  } else if (x < 8) {
    return (runif(1, min = 700, max = 1500))
  } else if (x < 10) {
    return (runif(1, min = 700, max = 1500))
  }
  return (runif(1, min = 600, max = 1200))
}
y_values <- unlist(lapply(x_values, transform))

df_scatter_simpsons <- data.frame(x=x_values, y=y_values)
simpsons_scatter_plot <- ggplot(df_scatter_simpsons, aes(x=x, y=y)) +
  geom_point() +
  geom_smooth(method = lm, color="black") +
  theme_classic() +
  xlab("Average Daily Working Hours") +
  ylab("Salary ($)") +
  ggtitle("Salary vs. Daily Working Hours for Cities A and B") +
  theme(axis.title.x = element_text(margin = margin(t=20, r=0, b=0, l=0, unit="pt")),
        axis.title.y = element_text(margin = margin(t=0, r=20, b=0, l=0, unit="pt")),
        plot.title = element_text(margin = margin(t=0, r=0, b=20, l=0, unit="pt")),
        aspect.ratio = scatter_asp_ratio)

simpsons_scatter_plot