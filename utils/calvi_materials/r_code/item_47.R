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
# ## Scatterplot
# Q: True or False: If the temperature gets higher than 100°F, then the bottles of water sold must be greater than 750. \
# A. True \
# B. False * \
# C. Cannot be inferred / Inadequate Information
#

set.seed(123)
x_values <- as.double(seq(from=10, to=90, by=2))
transform <- function (x) {
  if (x < 20) {
    return (runif(1, min = 1, max = 100))
  } else if (x < 30) {
    return (runif(1, min = 50, max = 150))
  } else if (x < 40) {
    return (runif(1, min = 100, max = 200))
  } else if (x < 50) {
    return (runif(1, min = 100, max = 300))
  } else if (x < 60) {
    return (runif(1, min = 180, max = 500))
  }
  return (runif(1, min = 300, max = 1000))
}
y_values <- unlist(lapply(x_values, transform))

df_scatter_line <- data.frame(x=x_values, y=y_values)
scatter_plot_line <- ggplot(df_scatter_line, aes(x=x, y=y)) +
  geom_point() +
  geom_smooth(method="lm", se=FALSE, color="black") +
  scale_x_continuous(labels=seq(from=10, to=90, by=5), breaks = seq(from=10, to=90, by=5)) +
  theme_classic() +
  xlab("Temperature (°F)") +
  ylab("Bottles of Water Sold") +
  ggtitle("Temperature vs. Bottles of Water Sold") +
  theme(axis.title.x = element_text(margin = margin(t=20, r=0, b=0, l=0, unit="pt")),
        axis.title.y = element_text(margin = margin(t=0, r=20, b=0, l=0, unit="pt")),
        plot.title = element_text(margin = margin(t=0, r=0, b=20, l=0, unit="pt")),
        aspect.ratio = scatter_asp_ratio,
        panel.grid.major = element_line())

scatter_plot_line