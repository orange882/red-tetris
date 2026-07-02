var COLS = 10;
var ROWS = 20;
var BLOCK_SIZE = 30;

var SHAPES = {
    I: [[1,1,1,1]],
    O: [[1,1],[1,1]],
    T: [[0,1,0],[1,1,1]],
    S: [[0,1,1],[1,1,0]],
    Z: [[1,1,0],[0,1,1]],
    J: [[1,0,0],[1,1,1]],
    L: [[0,0,1],[1,1,1]]
};

var COLORS = {
    I: "#FF6B6B",
    O: "#DC143C",
    T: "#FF4444",
    S: "#CC0000",
    Z: "#FF8C00",
    J: "#B22222",
    L: "#FFB6C1"
};

var SHAPE_KEYS = ["I","O","T","S","Z","J","L"];

var board = [];
var currentPiece = null;
var nextPiece = null;
var gameState = "IDLE";
var score = 0;
var totalLines = 0;
var level = 1;
var startTime = 0;
var elapsedTime = 0;
var timerInterval = null;
var dropInterval = 1000;
var lastDropTime = 0;
var animFrameId = null;
var isLoggedIn = false;

var canvas = null;
var ctx = null;
var nextCanvas = null;
var nextCtx = null;

function initGamePage() {
    var token = getToken();
    isLoggedIn = !!token;
    var username = localStorage.getItem("username") || "";
    var userDisplay = document.getElementById("userDisplay");
    var logoutLink = document.getElementById("logoutLink");
    var guestHint = document.getElementById("guestHint");
    if (userDisplay && token) {
        userDisplay.textContent = username;
    }
    if (logoutLink && token) {
        logoutLink.style.display = "inline";
    }
    if (guestHint && !token) {
        guestHint.style.display = "block";
    }
    canvas = document.getElementById("gameCanvas");
    ctx = canvas.getContext("2d");
    nextCanvas = document.getElementById("nextCanvas");
    nextCtx = nextCanvas.getContext("2d");
    drawEmptyBoard();
    drawNextPreview();
    if (isLoggedIn) {
        loadBestScore();
    }
}

async function loadBestScore() {
    var res = await apiGet("/api/score/best");
    if (res.code === 200) {
        var el = document.getElementById("bestScoreDisplay");
        if (el) el.textContent = res.data.best_score || 0;
    }
}

function createBoard() {
    var b = [];
    for (var r = 0; r < ROWS; r++) {
        b[r] = [];
        for (var c = 0; c < COLS; c++) {
            b[r][c] = null;
        }
    }
    return b;
}

function randomShape() {
    var key = SHAPE_KEYS[Math.floor(Math.random() * SHAPE_KEYS.length)];
    return {
        shape: SHAPES[key].map(function(row){ return row.slice(); }),
        color: COLORS[key],
        key: key,
        row: 0,
        col: Math.floor((COLS - SHAPES[key][0].length) / 2)
    };
}

function hasCollision(shape, row, col) {
    for (var r = 0; r < shape.length; r++) {
        for (var c = 0; c < shape[r].length; c++) {
            if (shape[r][c]) {
                var newRow = row + r;
                var newCol = col + c;
                if (newCol < 0 || newCol >= COLS) return true;
                if (newRow >= ROWS) return true;
                if (newRow >= 0 && board[newRow][newCol] !== null) return true;
            }
        }
    }
    return false;
}

function rotatePiece(piece) {
    var shape = piece.shape;
    var rows = shape.length;
    var cols = shape[0].length;
    var newShape = [];
    for (var c = 0; c < cols; c++) {
        newShape[c] = [];
        for (var r = rows - 1; r >= 0; r--) {
            newShape[c].push(shape[r][c]);
        }
    }
    return newShape;
}

function lockPiece() {
    var shape = currentPiece.shape;
    for (var r = 0; r < shape.length; r++) {
        for (var c = 0; c < shape[r].length; c++) {
            if (shape[r][c]) {
                var boardRow = currentPiece.row + r;
                var boardCol = currentPiece.col + c;
                if (boardRow >= 0 && boardRow < ROWS && boardCol >= 0 && boardCol < COLS) {
                    board[boardRow][boardCol] = currentPiece.color;
                }
            }
        }
    }
}

function clearLines() {
    var cleared = 0;
    for (var r = ROWS - 1; r >= 0; r--) {
        var full = true;
        for (var c = 0; c < COLS; c++) {
            if (board[r][c] === null) { full = false; break; }
        }
        if (full) {
            board.splice(r, 1);
            var emptyRow = [];
            for (var c2 = 0; c2 < COLS; c2++) emptyRow.push(null);
            board.unshift(emptyRow);
            cleared++;
            r++;
        }
    }
    if (cleared > 0) {
        var points = [0, 100, 300, 500, 800];
        score += (points[cleared] || 800) * level;
        totalLines += cleared;
        level = Math.floor(totalLines / 10) + 1;
        dropInterval = Math.max(100, 1000 - (level - 1) * 80);
        updateDisplay();
    }
    return cleared;
}

function updateDisplay() {
    var scoreEl = document.getElementById("scoreDisplay");
    var linesEl = document.getElementById("linesDisplay");
    var levelEl = document.getElementById("levelDisplay");
    if (scoreEl) scoreEl.textContent = score;
    if (linesEl) linesEl.textContent = totalLines;
    if (levelEl) levelEl.textContent = level;
}

function updateTimeDisplay() {
    var now = Date.now();
    elapsedTime = Math.floor((now - startTime) / 1000);
    var mins = Math.floor(elapsedTime / 60);
    var secs = elapsedTime % 60;
    var timeEl = document.getElementById("timeDisplay");
    if (timeEl) timeEl.textContent = mins + ":" + (secs < 10 ? "0" : "") + secs;
}

function drawBlock(context, x, y, color, size) {
    context.fillStyle = color;
    context.fillRect(x * size, y * size, size, size);
    context.strokeStyle = "#3d0000";
    context.lineWidth = 1;
    context.strokeRect(x * size, y * size, size, size);
    context.fillStyle = "rgba(255,255,255,0.15)";
    context.fillRect(x * size + 2, y * size + 2, size - 4, size / 3);
}

function drawBoard() {
    ctx.fillStyle = "#8B0000";
    ctx.fillRect(0, 0, canvas.width, canvas.height);
    ctx.strokeStyle = "#5a0000";
    ctx.lineWidth = 0.5;
    for (var r = 0; r < ROWS; r++) {
        for (var c = 0; c < COLS; c++) {
            ctx.strokeRect(c * BLOCK_SIZE, r * BLOCK_SIZE, BLOCK_SIZE, BLOCK_SIZE);
        }
    }
    for (var r2 = 0; r2 < ROWS; r2++) {
        for (var c2 = 0; c2 < COLS; c2++) {
            if (board[r2][c2] !== null) {
                drawBlock(ctx, c2, r2, board[r2][c2], BLOCK_SIZE);
            }
        }
    }
    if (currentPiece && gameState === "PLAYING") {
        var shape = currentPiece.shape;
        for (var r3 = 0; r3 < shape.length; r3++) {
            for (var c3 = 0; c3 < shape[r3].length; c3++) {
                if (shape[r3][c3]) {
                    drawBlock(ctx, currentPiece.col + c3, currentPiece.row + r3, currentPiece.color, BLOCK_SIZE);
                }
            }
        }
    }
}

function drawNextPreview() {
    if (!nextCtx) return;
    nextCtx.fillStyle = "#2d0000";
    nextCtx.fillRect(0, 0, 120, 120);
    if (!nextPiece) return;
    var shape = nextPiece.shape;
    var blockSize = 25;
    var offsetX = Math.floor((120 - shape[0].length * blockSize) / 2);
    var offsetY = Math.floor((120 - shape.length * blockSize) / 2);
    for (var r = 0; r < shape.length; r++) {
        for (var c = 0; c < shape[r].length; c++) {
            if (shape[r][c]) {
                nextCtx.fillStyle = nextPiece.color;
                nextCtx.fillRect(offsetX + c * blockSize + 2, offsetY + r * blockSize + 2, blockSize - 4, blockSize - 4);
                nextCtx.strokeStyle = "#3d0000";
                nextCtx.lineWidth = 1;
                nextCtx.strokeRect(offsetX + c * blockSize + 2, offsetY + r * blockSize + 2, blockSize - 4, blockSize - 4);
            }
        }
    }
}

function drawEmptyBoard() {
    ctx.fillStyle = "#8B0000";
    ctx.fillRect(0, 0, canvas.width, canvas.height);
    ctx.strokeStyle = "#5a0000";
    ctx.lineWidth = 0.5;
    for (var r = 0; r < ROWS; r++) {
        for (var c = 0; c < COLS; c++) {
            ctx.strokeRect(c * BLOCK_SIZE, r * BLOCK_SIZE, BLOCK_SIZE, BLOCK_SIZE);
        }
    }
    ctx.fillStyle = "#FF4444";
    ctx.font = "20px Microsoft YaHei";
    ctx.textAlign = "center";
    ctx.fillText("点击「开始游戏」", canvas.width / 2, canvas.height / 2);
}

function gameLoop(timestamp) {
    if (gameState !== "PLAYING") return;
    if (timestamp - lastDropTime > dropInterval) {
        if (!hasCollision(currentPiece.shape, currentPiece.row + 1, currentPiece.col)) {
            currentPiece.row++;
        } else {
            lockPiece();
            clearLines();
            currentPiece = nextPiece;
            nextPiece = randomShape();
            drawNextPreview();
            if (hasCollision(currentPiece.shape, currentPiece.row, currentPiece.col)) {
                gameOver();
                return;
            }
        }
        lastDropTime = timestamp;
    }
    drawBoard();
    animFrameId = requestAnimationFrame(gameLoop);
}

function startGame() {
    board = createBoard();
    score = 0;
    totalLines = 0;
    level = 1;
    dropInterval = 1000;
    elapsedTime = 0;
    startTime = Date.now();
    currentPiece = randomShape();
    nextPiece = randomShape();
    gameState = "PLAYING";
    updateDisplay();
    drawNextPreview();
    document.getElementById("startBtn").style.display = "none";
    document.getElementById("pauseBtn").style.display = "inline-block";
    document.getElementById("gameOverOverlay").classList.remove("show");
    if (timerInterval) clearInterval(timerInterval);
    timerInterval = setInterval(updateTimeDisplay, 1000);
    lastDropTime = performance.now();
    animFrameId = requestAnimationFrame(gameLoop);
}

function togglePause() {
    if (gameState === "PLAYING") {
        gameState = "PAUSED";
        document.getElementById("pauseBtn").textContent = "继续";
        if (animFrameId) cancelAnimationFrame(animFrameId);
        if (timerInterval) clearInterval(timerInterval);
        ctx.fillStyle = "rgba(0,0,0,0.6)";
        ctx.fillRect(0, 0, canvas.width, canvas.height);
        ctx.fillStyle = "#FF4444";
        ctx.font = "28px Microsoft YaHei";
        ctx.textAlign = "center";
        ctx.fillText("已暂停", canvas.width / 2, canvas.height / 2);
    } else if (gameState === "PAUSED") {
        gameState = "PLAYING";
        document.getElementById("pauseBtn").textContent = "暂停";
        startTime = Date.now() - elapsedTime * 1000;
        timerInterval = setInterval(updateTimeDisplay, 1000);
        lastDropTime = performance.now();
        animFrameId = requestAnimationFrame(gameLoop);
    }
}

async function gameOver() {
    gameState = "GAME_OVER";
    if (animFrameId) cancelAnimationFrame(animFrameId);
    if (timerInterval) clearInterval(timerInterval);
    var bestScore = 0;
    if (isLoggedIn) {
        await apiPost("/api/score/save", {score: score, lines: totalLines, duration: elapsedTime});
        var bestRes = await apiGet("/api/score/best");
        if (bestRes.code === 200) {
            bestScore = bestRes.data.best_score || 0;
        }
    }
    document.getElementById("finalScore").textContent = score;
    document.getElementById("finalLines").textContent = totalLines;
    var mins = Math.floor(elapsedTime / 60);
    var secs = elapsedTime % 60;
    document.getElementById("finalTime").textContent = mins + ":" + (secs < 10 ? "0" : "") + secs;
    document.getElementById("finalBest").textContent = bestScore;
    var badge = document.getElementById("newRecordBadge");
    if (badge) badge.style.display = (score > 0 && score >= bestScore) ? "inline" : "none";
    document.getElementById("gameOverOverlay").classList.add("show");
    document.getElementById("startBtn").style.display = "none";
    document.getElementById("pauseBtn").style.display = "none";
    if (isLoggedIn) loadBestScore();
}

function restartGame() {
    document.getElementById("gameOverOverlay").classList.remove("show");
    startGame();
}

function goHome() {
    window.location.href = "/game.html";
}

function getGhostRow() {
    var ghostRow = currentPiece.row;
    while (!hasCollision(currentPiece.shape, ghostRow + 1, currentPiece.col)) {
        ghostRow++;
    }
    return ghostRow;
}

document.addEventListener("keydown", function(e) {
    if (gameState !== "PLAYING" && e.key !== "p" && e.key !== "P") return;
    if (!currentPiece) return;
    switch(e.key) {
        case "ArrowLeft":
            e.preventDefault();
            if (!hasCollision(currentPiece.shape, currentPiece.row, currentPiece.col - 1)) {
                currentPiece.col--;
            }
            break;
        case "ArrowRight":
            e.preventDefault();
            if (!hasCollision(currentPiece.shape, currentPiece.row, currentPiece.col + 1)) {
                currentPiece.col++;
            }
            break;
        case "ArrowDown":
            e.preventDefault();
            if (!hasCollision(currentPiece.shape, currentPiece.row + 1, currentPiece.col)) {
                currentPiece.row++;
                score += 1;
                updateDisplay();
            }
            break;
        case "ArrowUp":
            e.preventDefault();
            var rotated = rotatePiece(currentPiece);
            if (!hasCollision(rotated, currentPiece.row, currentPiece.col)) {
                currentPiece.shape = rotated;
            }
            break;
        case " ":
            e.preventDefault();
            var dropDist = 0;
            while (!hasCollision(currentPiece.shape, currentPiece.row + 1, currentPiece.col)) {
                currentPiece.row++;
                dropDist++;
            }
            score += dropDist * 2;
            updateDisplay();
            break;
        case "p":
        case "P":
            e.preventDefault();
            togglePause();
            break;
    }
});