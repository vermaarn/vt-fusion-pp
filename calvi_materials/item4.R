library(tidyverse)
library(ggplot2)

# Parameters
bar_asp_ratio <- 16/16

# Data
df2 <- data.frame(x=c('Store A', 'Store B'), y=c(35, 40))

# Create visualization
p <- ggplot(data=df2, aes(x=x, y=y)) +
  geom_bar(stat="identity", 
           fill="steelblue",
           color="black") + 
  coord_cartesian(ylim=c(34,40), expand=FALSE) + 
  ylab("Price ($)") +
  ggtitle("Water Bottle Price from Stores A and B") +
  theme_classic() +
  theme(axis.title.x=element_blank(),
        aspect.ratio = bar_asp_ratio,
        axis.title.y = element_text(margin = margin(t=0, r=20, b=0, l=0, unit="pt")),
        plot.title = element_text(margin = margin(t=0, r=0, b=20, l=0, unit="pt"))) 