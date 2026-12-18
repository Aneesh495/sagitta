CC ?= clang
CFLAGS ?= -Wall -Wextra -O2 -std=c11 -pedantic
INCLUDES = -Isrc/include -Isim/engine -Isim/scada

SIM_SRC = sim/engine/corridor_model.c \
          sim/engine/weather_generator.c \
          sim/engine/sagitta_sim.c \
          sim/scada/dnp3_gateway.c \
          sim/main_sim.c

TEST_SRC = tests/test_runner.c \
           tests/unit/test_thermal.c \
           tests/unit/test_catenary.c \
           tests/unit/test_vibration.c \
           tests/unit/test_wavefront.c \
           tests/unit/test_crypto.c \
           tests/unit/test_power.c \
           tests/integration/test_corridor_pipeline.c \
           sim/engine/corridor_model.c \
           sim/engine/weather_generator.c \
           sim/engine/sagitta_sim.c \
           sim/scada/dnp3_gateway.c

HEADERS = $(wildcard src/include/*.h sim/engine/*.h sim/scada/*.h)
BIN_DIR = bin

.PHONY: all clean test sim lint format check-style

all: $(BIN_DIR)/sagitta_sim $(BIN_DIR)/sagitta_test

$(BIN_DIR):
	mkdir -p $(BIN_DIR)

$(BIN_DIR)/sagitta_sim: $(SIM_SRC) $(HEADERS) | $(BIN_DIR)
	$(CC) $(CFLAGS) $(INCLUDES) $(SIM_SRC) -lm -o $@

$(BIN_DIR)/sagitta_test: $(TEST_SRC) $(HEADERS) tests/test_runner.h | $(BIN_DIR)
	$(CC) $(CFLAGS) $(INCLUDES) $(TEST_SRC) -lm -o $@

$(BIN_DIR)/assert_near_contract: tests/assert_near_contract.c tests/test_runner.h | $(BIN_DIR)
	$(CC) $(CFLAGS) tests/assert_near_contract.c -lm -o $@

test: $(BIN_DIR)/sagitta_test $(BIN_DIR)/assert_near_contract
	python3 -m unittest discover -s tests -p test_nesc_syntax_validator.py
	./$(BIN_DIR)/sagitta_test
	./$(BIN_DIR)/assert_near_contract

sim: $(BIN_DIR)/sagitta_sim
	./$(BIN_DIR)/sagitta_sim --steps 5

lint: check-style
	python3 tools/nesc_syntax_validator.py

check-style:
	python3 tools/verify_style.py

clean:
	rm -rf $(BIN_DIR)
