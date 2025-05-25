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
# ## Scatterplot (downward arrow)
# Q: What is the trend of the growth for plant species P as the number of hours of sunlight exposure per month increases? \
# A. Generally increases \
# B. Generally decreases * \
# C. Generally constant \
# D. Cannot be inferred / Inadequate Information
#

set.seed(123)
x_values <- as.double(seq(from=20, to=1000))
transform <- function (x) {
  return (1000000-(x*x))
}
y_values <- unlist(lapply(x_values, transform))
y_values <- y_values + rnorm(981, mean = 50, sd=110000)
df_scatter <- data.frame(x=x_values, y=y_values)
df_scatter <- df_scatter %>%
  filter(y >= 2) %>%
  mutate(y = y / 1000) %>%
  mutate(x = x * 0.35)
scatter_plot <- ggplot(df_scatter, aes(x=x, y=y)) +
  geom_point() +
  ylim(0, 1500) +
  scale_y_reverse() +
  theme_classic() +
  xlab("Sunlight Exposure (hours)") +
  ylab("Growth (mm)") +
  ggtitle("Hours of Sunlight per Month vs. Growth for Plant Species P") +
  theme(axis.title.x = element_text(margin = margin(t=20, r=0, b=0, l=0, unit="pt")),
        axis.title.y = element_text(margin = margin(t=0, r=20, b=0, l=0, unit="pt")),
        plot.title = element_text(margin = margin(t=0, r=0, b=20, l=0, unit="pt")),
        aspect.ratio = scatter_asp_ratio) +
  annotate("segment", x=-50, xend=-50, y=100, yend=1280, size=0.5, arrow=arrow(length = unit(3, "mm"))) +
  coord_cartesian(xlim=c(0, 350), clip="off")

scatter_plot