NAME = replace
CXX = c++
CXXFLAGS = -Wall -Wextra -Werror -std=c++98
SRCS = main.cpp
OBJ_DIR = obj
OBJS = $(SRCS:%.cpp=$(OBJ_DIR)/%.o)
DEPS = $(OBJS:.o=.d)

all: $(NAME)

$(NAME): $(OBJS)
	$(CXX) $(CXXFLAGS) $(OBJS) -o $@

$(OBJ_DIR)/%.o: %.cpp
	@mkdir -p $(OBJ_DIR)
	$(CXX) $(CXXFLAGS) -MMD -MP -c $< -o $@

-include $(DEPS)

clean:
	rm -rf $(OBJ_DIR)
fclean: clean
	rm -f $(NAME)
re: fclean
	$(MAKE) all
test: $(NAME)
	@set -eu; work=$$(mktemp -d); trap 'rm -rf "$$work"' 0; \
	printf 'aaaaa\n' > "$$work/input"; \
	./$(NAME) "$$work/input" aa X; \
	printf 'XXa\n' | cmp - "$$work/input.replace"; \
	mkdir "$$work/folder"; \
	if ./$(NAME) "$$work/folder" a b 2>/dev/null; then exit 1; fi; \
	test ! -e "$$work/folder.replace"; \
	echo "replace tests passed"

.PHONY: all clean fclean re test
