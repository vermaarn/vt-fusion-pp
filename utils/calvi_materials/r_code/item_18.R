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
# ## Scatterplot (bubble chart)
# Q: Which of the following is true about company Z? \
# A. Employee satisfaction rating decreases as the annual number of vacation days increases. \
# B. More employees have a satisfaction rating at B than those who have a rating at C. \
# C. More employees have vacation days at D than those at A. * \
# D. None of the above
#
#

set.seed(123)
x_values <- as.double(seq(from=1, to=12, by=2))
transform <- function (x) {
  if (x < 2) {
    return (runif(1, min = 50, max = 500))
  } else if (x < 4) {
    return (runif(1, min = 65, max = 700))
  } else if (x < 6) {
    return (runif(1, min = 90, max = 1000))
  } else if (x < 8) {
    return (runif(1, min = 150, max = 1500))
  } else if (x < 10) {
    return (runif(1, min = 200, max = 1800))
  }
  return (runif(1, min = 300, max = 2000))
}
y_values <- unlist(lapply(x_values, transform))

df_bubble_scatter <- data.frame(x=x_values, y=y_values, Employees=sample(seq(from=500, to=5000, by=500), size=6, replace=TRUE))
df_bubble_scatter <- df_bubble_scatter %>%
  mutate(y = y/200)

bubble_scatter_plot <- ggplot(df_bubble_scatter, aes(x=x, y=y, size=Employees)) +
  geom_point(color="firebrick") +
  scale_size(range = c(15, 5), name = "Number of Employees") +
  theme_classic() +
  ylim(0, 10) +
  xlim(0, 12) +
  xlab("Number of Vacation Days per Year") +
  ylab("Employee Satisfaction Rating") +
  ggtitle("Annual Number of Vacation Days vs. Employee Satisfaction Rating in Company Z") +
  theme(axis.title.x = element_text(margin = margin(t=20, r=0, b=0, l=0, unit="pt")),
        axis.title.y = element_text(margin = margin(t=0, r=20, b=0, l=0, unit="pt")),
        plot.title = element_text(margin = margin(t=0, r=0, b=20, l=0, unit="pt")),
        aspect.ratio = scatter_asp_ratio) +
  annotate("text", x=7.6, y=5.9, label="B", fontface="bold") +
  annotate("text", x=9.6, y=7.9, label="C", fontface="bold") +
  annotate("text", x=1.9, y=0.4, label="A", fontface="bold") +
  annotate("text", x=11.5, y=1.6, label="D", fontface="bold")

bubble_scatter_plot