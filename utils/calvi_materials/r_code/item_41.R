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
# ## Scatterplot (opacity = 100%)
# Q: Does brand A manufacture fireworks that can last longer than 30 seconds? \
# A. Yes \
# B. No \
# C. Cannot be inferred / Inadequate Information *
#

set.seed(123)
x_values_A <- as.double(seq(from=0.1, to=7, by=0.02))
x_values_B <- as.double(seq(from=4, to=9, by=0.015))
x_values_C <- as.double(seq(from=1, to=5, by=0.02))
x_values_D <- as.double(seq(from=4, to=8, by=0.02))
transform_A <- function (x) {
  if (x < 4) {
    return (runif(1, min = 1, max = 20))
  }

  return (runif(1, min = 10, max = 28))
}

transform_B <- function (x) {
  if (x < 6) {
    return (runif(1, min = 20, max = 30))
  } else if (x < 7) {
    return (runif(1, min = 25, max = 35))
  }

  return (runif(1, min = 30, max = 40))
}

transform_C <- function (x) {
  if (x < 2) {
    return (runif(1, min = 10, max = 30))
  } else if (x < 4) {
    return (runif(1, min = 15, max = 35))
  }
  return (runif(1, min = 10, max = 40))
}
transform_D <- function (x) {
  if (x < 5) {
    return (runif(1, min = 10, max = 40))
  } else if (x < 7) {
    return (runif(1, min = 20, max = 30))
  }
  return (runif(1, min = 15, max = 35))
}
y_values_A <- unlist(lapply(x_values_A, transform_A))
y_values_B <- unlist(lapply(x_values_B, transform_B))
y_values_C <- unlist(lapply(x_values_C, transform_C))
y_values_D <- unlist(lapply(x_values_D, transform_D))

df_scatter_A <- data.frame(x=x_values_A, y=y_values_A, Brand=rep(c("A"), 346))
df_scatter_B <- data.frame(x=x_values_B, y=y_values_B, Brand=rep(c("B"), 334))
df_scatter_overplot <- data.frame(x=x_values_B, y=y_values_B, Brand=rep(c("A"), 334))
df_scatter_C <- data.frame(x=x_values_C, y=y_values_C, Brand=rep(c("C"), 201))
df_scatter_D <- data.frame(x=x_values_D, y=y_values_D, Brand=rep(c("D"), 201))

df_scatter_A <- df_scatter_A %>%
  filter(x < 5.5)
df_scatter_A$x[1] <- 6
df_scatter_A$y[1] <- 18
df_scatter_A$x[2] <- 6.5
df_scatter_A$y[2] <- 21
df_scatter_A$x[3] <- 6.3
df_scatter_A$y[3] <- 20
df_scatter_A$x[4] <- 7
df_scatter_A$y[4] <- 20
df_scatter_A$x[4] <- 7.2
df_scatter_A$y[4] <- 27

df_scatter_B$x[1] <- 5.5
df_scatter_B$y[1] <- 31
df_scatter_B$x[2] <- 5.8
df_scatter_B$y[2] <- 33
df_scatter_B$x[3] <- 6.5
df_scatter_B$y[3] <- 38
df_scatter_B$x[4] <- 6.8
df_scatter_B$y[4] <- 36
df_scatter_B$x[5] <- 6.9
df_scatter_B$y[5] <- 37
df_scatter_B$x[6] <- 7.8
df_scatter_B$y[6] <- 42
df_scatter_B$x[7] <- 8.2
df_scatter_B$y[7] <- 41
df_scatter_B$x[8] <- 8.5
df_scatter_B$y[8] <- 29
df_scatter_B$x[9] <- 8.4
df_scatter_B$y[9] <- 29.5
df_scatter_B$x[10] <- 8.6
df_scatter_B$y[10] <- 29.5
df_scatter_B$x[11] <- 8.8
df_scatter_B$y[11] <- 28
df_scatter_B$x[12] <- 6.7
df_scatter_B$y[12] <- 37

df_scatter_all <- rbind(df_scatter_A, df_scatter_overplot, df_scatter_B, df_scatter_C, df_scatter_D)

scatter_plot_line <- ggplot(df_scatter_all, aes(x=x, y=y, color=Brand)) +
  geom_point(size=2) +
  theme_classic() +
  xlab("Weight (lbs)") +
  ylab("Duration (seconds)") +
  ggtitle("Weight vs. Duration for Four Brands of Fireworks in City Z") +
  theme(axis.title.x = element_text(margin = margin(t=20, r=0, b=0, l=0, unit="pt")),
        axis.title.y = element_text(margin = margin(t=0, r=20, b=0, l=0, unit="pt")),
        plot.title = element_text(margin = margin(t=0, r=0, b=20, l=0, unit="pt")),
        aspect.ratio = scatter_asp_ratio) +
  scale_color_manual(name="Brands", values=c("#016c59", "#1c9099", "#67a9cf", "#d0d1e6"))

scatter_plot_line