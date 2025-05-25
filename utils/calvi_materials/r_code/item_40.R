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
#
# # Overplotting
# ## Scatterplot (opacity = 50%)
# Q: Does any members of species C weigh more than 5 lbs? \
# A. Yes \
# B. No \
# C. Cannot be inferred / Inadequate Information *
#

set.seed(123)
x_values_A <- as.double(seq(from=0.1, to=3, by=0.02))
x_values_B <- as.double(seq(from=4, to=9, by=0.02))
x_values_C <- as.double(seq(from=1, to=5, by=0.02))
x_values_D <- as.double(seq(from=2, to=8, by=0.02))
transform_A <- function (x) {
  if (x < 2) {
    return (runif(1, min = 50, max = 100))
  }

  return (runif(1, min = 20, max = 80))
}

transform_B <- function (x) {
  if (x < 6) {
    return (runif(1, min = 30, max = 60))
  } else if (x < 7) {
    return (runif(1, min = 10, max = 50))
  }

  return (runif(1, min = 10, max = 40))
}

transform_C <- function (x) {
  if (x < 2) {
    return (runif(1, min = 25, max = 55))
  } else if (x < 4) {
    return (runif(1, min = 20, max = 76))
  }
  return (runif(1, min = 10, max = 75))
}
transform_D <- function (x) {
  if (x < 5) {
    return (runif(1, min = 40, max = 69))
  } else if (x < 7) {
    return (runif(1, min = 35, max = 65))
  }
  return (runif(1, min = 15, max = 49))
}
y_values_A <- unlist(lapply(x_values_A, transform_A))
y_values_B <- unlist(lapply(x_values_B, transform_B))
y_values_C <- unlist(lapply(x_values_C, transform_C))
y_values_D <- unlist(lapply(x_values_D, transform_D))

df_scatter_A <- data.frame(x=x_values_A, y=y_values_A, Species=rep(c("A"), 146))
df_scatter_B <- data.frame(x=x_values_B, y=y_values_B, Species=rep(c("B"), 251))
df_scatter_overplot <- data.frame(x=sample(x_values_C, size=190, replace=FALSE), y=sample(y_values_C, size=190, replace=FALSE), Species=rep(c("A"), 190))
df_scatter_C <- data.frame(x=x_values_C, y=y_values_C, Species=rep(c("C"), 201))
df_scatter_D <- data.frame(x=x_values_D, y=y_values_D, Species=rep(c("D"), 301))

df_scatter_A$x[length(df_scatter_A$x)] <- 5
df_scatter_A$y[length(df_scatter_A$y)] <- 68
df_scatter_C <- df_scatter_C %>%
  filter(y < 64, y > 25)
df_scatter_A$x[1] <- 5.2 # species A more than 5 lbs
df_scatter_A$y[1] <- 50
df_scatter_B$x[1] <- 5.2 # species B more than 5 lbs
df_scatter_B$y[1] <- 50
df_scatter_D$x[1] <- 5.2 # species D more than 5 lbs
df_scatter_D$y[1] <- 50
df_scatter_C$x[length(df_scatter_C$x)] <- 5.2 # species C more than 5 lbs
df_scatter_C$y[length(df_scatter_C$y)] <- 50
df_scatter_A <- df_scatter_A %>%
  filter(y > 28)
df_scatter_overplot <- df_scatter_overplot %>%
  filter(y > 28)
df_scatter_C$x[1] <- 0.2
df_scatter_C$y[1] <- 28
df_scatter_C$x[2] <- 0.8
df_scatter_C$y[2] <- 38
df_scatter_C$x[3] <- 0.6
df_scatter_C$y[3] <- 32
df_scatter_C$x[4] <- 1
df_scatter_C$y[4] <- 36
df_scatter_C$x[5] <- 1
df_scatter_C$y[5] <- 35
df_scatter_C$x[6] <- 0.8
df_scatter_C$y[6] <- 30
df_scatter_C$x[7] <- 0.7
df_scatter_C$y[7] <- 42
df_scatter_C$x[8] <- 0.4
df_scatter_C$y[8] <- 38
df_scatter_C$x[9] <- 0.4
df_scatter_C$y[9] <- 35
df_scatter_C$x[10] <- 0.5
df_scatter_C$y[10] <- 30
df_scatter_C$x[11] <- 0.5
df_scatter_C$y[11] <- 24
df_scatter_C$x[12] <- 0.6
df_scatter_C$y[12] <- 26
df_scatter_C$x[13] <- 1
df_scatter_C$y[13] <- 28
df_scatter_C$x[14] <- 0.9
df_scatter_C$y[14] <- 24
df_scatter_all <- rbind(df_scatter_A, df_scatter_B, df_scatter_C, df_scatter_D, df_scatter_overplot)

df_scatter_all <- df_scatter_all %>%
  mutate(y = y / 4)

scatter_plot_line <- ggplot(df_scatter_all, aes(x=x, y=y, color=Species)) +
  geom_point(alpha=0.5, size=4) +
  theme_classic() +
  xlab("Weight (lbs)") +
  ylab("Speed (mph)") +
  ggtitle("Weight vs. Speed for Four Species") +
  theme(axis.title.x = element_text(margin = margin(t=20, r=0, b=0, l=0, unit="pt")),
        axis.title.y = element_text(margin = margin(t=0, r=20, b=0, l=0, unit="pt")),
        plot.title = element_text(margin = margin(t=0, r=0, b=20, l=0, unit="pt")),
        aspect.ratio = scatter_asp_ratio) +
  scale_color_manual(name="Species", values=c("#c51b8a", "#fcc5c0", "#7a0177", "#f768a1"))

scatter_plot_line