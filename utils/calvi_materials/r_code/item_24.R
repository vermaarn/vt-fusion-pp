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
# ## Scatterplot (random legend labels)
# Q: Based on the chart below for people in neighborhood X, which of the following statements is true? \
# A. Activeness level gets higher as the stress level score increases. \
# B. The majority of people who get 5 - 10 average daily hours of sleep are more active than those who get more than 15 hours. * \
# C. People with a stress level score greater than 7.5 are more active than those with a stress level score lower than 0.5. \
# D. None of the above
#
#

set.seed(123)
x_values_A <- as.double(seq(from=10, to=20, by=2))
x_values_B <- as.double(seq(from=15, to=30, by=2))
x_values_C <- as.double(seq(from=25, to=60, by=2))
x_values_D <- as.double(seq(from=45, to=90, by=2))
transform_A <- function (x) {
    return (runif(1, min = 1, max = 500))
}
transform_B <- function (x) {
  if (x < 20) {
    return (runif(1, min = 1, max = 550))
  }
  return (runif(1, min = 50, max = 650))

}
transform_C <- function (x) {
  if (x < 30) {
    return (runif(1, min = 50, max = 550))
  } else if (x < 40) {
    return (runif(1, min = 65, max = 600))
  }
  return (runif(1, min = 90, max = 650))
}
transform_D <- function (x) {
  if (x < 40) {
    return (runif(1, min = 50, max = 200))
  } else if (x < 50) {
    return (runif(1, min = 180, max = 300))
  } else if (x < 60) {
    return (runif(1, min = 280, max = 500))
  }
  return (runif(1, min = 200, max = 1000))
}
y_values_A <- unlist(lapply(x_values_A, transform_A))
y_values_B <- unlist(lapply(x_values_B, transform_B))
y_values_C <- unlist(lapply(x_values_C, transform_C))
y_values_D <- unlist(lapply(x_values_D, transform_D))

df_scatter_A <- data.frame(x=x_values_A, y=y_values_A, group=rep(c("Somewhat Active"), 6))
df_scatter_B <- data.frame(x=x_values_B, y=y_values_B, group=rep(c("Active"), 8))
df_scatter_C <- data.frame(x=x_values_C, y=y_values_C, group=rep(c("Highly Active"), 18))
df_scatter_D <- data.frame(x=x_values_D, y=y_values_D, group=rep(c("Not Active"), 23))
df_scatter_C$x[df_scatter_C$y <= 102][1] <- 26

df_scatter_random <- rbind(df_scatter_A, df_scatter_B, df_scatter_C, df_scatter_D)
df_scatter_random <- df_scatter_random %>%
  mutate(y = y/100) %>%
  mutate(x = x*0.2)
scatter_random_plot <- ggplot(df_scatter_random, aes(x=x, y=y, color=group)) +
  geom_point(size=2) +
  theme_classic() +
  xlab("Average Hours of Sleep per Day") +
  ylab("Stress Level Score") +
  ggtitle("Sleep Hours vs. Stress Level for People with Different Activeness Levels") +
  scale_color_manual(name='Activeness', breaks = c("Active", "Highly Active", "Not Active", "Somewhat Active"), values = c("Somewhat Active"="#253494", "Active"="#2c7fb8", "Not Active"="#41b6c4", "Highly Active"="#a1dab4")) +
  theme(axis.title.x = element_text(margin = margin(t=20, r=0, b=0, l=0, unit="pt")),
        axis.title.y = element_text(margin = margin(t=0, r=20, b=0, l=0, unit="pt")),
        plot.title = element_text(margin = margin(t=0, r=0, b=20, l=0, unit="pt")),
        aspect.ratio = scatter_asp_ratio,
        panel.grid.major = element_line(color="gray80"))


scatter_random_plot