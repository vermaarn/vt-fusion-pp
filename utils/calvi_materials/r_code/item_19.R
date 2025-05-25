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
# ## Scatterplot (inverted y-axis)
# Q: What is the trend of the survival rate as weight increases for species Z? \
# A. Generally increases * \
# B. Generally decreases \
# C. Generally constant \
# D. Cannot be inferred / Inadequate Information
#

set.seed(123)
x_values <- as.double(seq(from=20, to=500))
transform <- function (x) {
  return (x*x / 5000 - 30)
}
y_values <- unlist(lapply(x_values, transform))

y_values <- y_values + rnorm(481, mean = 50, sd=5)

df_scatter <- data.frame(x=x_values, y=y_values)

scatter_plot <- ggplot(df_scatter, aes(x=x, y=y)) +
  geom_point() +
  scale_y_reverse() +
  theme_classic() +
  xlab("Weight (lbs)") +
  ylab("Survival Rate (%)") +
  ggtitle("Weight vs. Survival Rate for Species Z") +
  theme (axis.title.x = element_text(margin = margin(t=20, r=0, b=0, l=0, unit="pt")),
        axis.title.y = element_text(margin = margin(t=0, r=20, b=0, l=0, unit="pt")),
        plot.title = element_text(margin = margin(t=0, r=0, b=20, l=0, unit="pt")),
        aspect.ratio = scatter_asp_ratio)

scatter_plot