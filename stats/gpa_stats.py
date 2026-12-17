<!DOCTYPE html>
<html lang="ja">
<head>
    <meta charset="UTF-8">
    <title>Grade Archive</title>
    <link rel="stylesheet" href="{{ url_for('static', filename='base-style.css') }}">
</head>
<body>
    <h1>Grade Archive</h1>
    <p>ユーザーごとの教科成績を管理するアプリ</p>
    <ul>
      <li><a href="{{ url_for('user.list') }}">ユーザー</a></li>
      <li><a href="{{ url_for('subject.list') }}">教科</a></li>
      <li><a href="{{ url_for('grade.list') }}">成績</a></li>
    </ul>

    <!-- 教科ごとの評価の割合 -->
    <h2>教科ごとの評価の割合（不可が少ない順）</h2>
    <div style="max-width: 800px;">
        <canvas id="subjectChart"></canvas>
    </div>

    <!-- GPAと単位数の散布図 -->
    <div style="display: flex; align-items: center; gap: 16px; flex-wrap: wrap;">
        <h2>GPAと単位数</h2>
        <label>
            自分のGPA
            <input id="myGpa" type="number" min="0" max="4" step="0.01" placeholder="例: 3.20" style="width: 80px;">
        </label>
        <label>
            自分の単位数
            <input id="myCredits" type="number" min="0" step="1" placeholder="例: 40" style="width: 80px;">
        </label>
    </div>
    <canvas id="gpaChart"></canvas>

    <script src="https://cdn.jsdelivr.net/npm/chart.js@4"></script>

    <!-- 教科ごとの評価の割合のグラフ -->
    <script>
    const subjectStats = {{ subject_stats | tojson }};
        // 1つの評価につき、色と教科ごとの割合（%）を用意する
    const rates = ['不可', '可', '良', '優', '秀'];
    const colors = ['#d9534f', '#cfe2f3', '#9fc5e8', '#5b9bd5', '#1f4e79'];
    const subjectDatasets = rates.map((rate, i) => ({
      label: rate,
      data: subjectStats.map(s => s.counts[rate] / s.total * 100),
      backgroundColor: colors[i],
      maxBarThickness: 40
    }));

    new Chart(document.getElementById('subjectChart'), {
      type: 'bar',
      data: {
        labels: subjectStats.map(s => `${s.name}（${s.total}人）`),
        datasets: subjectDatasets
      },
      options: {
        indexAxis: 'y',
        scales: {
          x: { stacked: true, max: 100, title: { display: true, text: '割合（%）' } },
          y: { stacked: true }
        }
      }
    });
    </script>

    <!-- GPAと単位数のグラフ -->
    <script>
    const gpaStats = {{ gpa_stats | tojson }};
    const maxCredits = gpaStats.length
      ? Math.max(...gpaStats.map((point) => point.y))
      : 0;
    const maxGpa = gpaStats.length
      ? Math.max(...gpaStats.map((point) => point.x))
      : 0;
    const yMax = Math.max(20, Math.ceil((maxCredits + 1) / 10) * 10);

    // 星の形を描く
    function makeStarImage() {
      const canvas = document.createElement('canvas');
      canvas.width = 48;
      canvas.height = 48;
      const ctx = canvas.getContext('2d');
      const cx = 24;
      const cy = 24;
      const outer = 20;
      const inner = 8;
      ctx.beginPath();
      for (let i = 0; i < 10; i++) {
        const radius = i % 2 === 0 ? outer : inner;
        const angle = -Math.PI / 2 + i * Math.PI / 5;
        const x = cx + radius * Math.cos(angle);
        const y = cy + radius * Math.sin(angle);
        if (i === 0) ctx.moveTo(x, y);
        else ctx.lineTo(x, y);
      }
      ctx.closePath();
      ctx.fillStyle = '#ffd700';
      ctx.fill();
      ctx.lineWidth = 2;
      ctx.strokeStyle = '#f9a825';
      ctx.stroke();
      return canvas;
    }

    // 三角の形を描く
    function makeTriangleImage() {
      const canvas = document.createElement('canvas');
      canvas.width = 48;
      canvas.height = 48;
      const ctx = canvas.getContext('2d');
      ctx.beginPath();
      ctx.moveTo(24, 6);
      ctx.lineTo(43, 40);
      ctx.lineTo(5, 40);
      ctx.closePath();
      ctx.fillStyle = '#2e9e4f';
      ctx.fill();
      ctx.lineWidth = 2;
      ctx.strokeStyle = '#1b6b34';
      ctx.stroke();
      return canvas;
    }

    // ハートの形を描く
    function makeHeartImage() {
      const canvas = document.createElement('canvas');
      canvas.width = 48;
      canvas.height = 48;
      const ctx = canvas.getContext('2d');
      ctx.beginPath();
      ctx.moveTo(24, 42);
      ctx.bezierCurveTo(4, 28, 4, 8, 15, 8);
      ctx.bezierCurveTo(20, 8, 24, 12, 24, 17);
      ctx.bezierCurveTo(24, 12, 28, 8, 33, 8);
      ctx.bezierCurveTo(44, 8, 44, 28, 24, 42);
      ctx.closePath();
      ctx.fillStyle = '#ff4081';
      ctx.fill();
      ctx.lineWidth = 2;
      ctx.strokeStyle = '#c2185b';
      ctx.stroke();
      return canvas;
    }

    const heartImage = makeHeartImage();
    const starPoints = gpaStats.filter((point) => point.x === maxGpa);
    const trianglePoints = gpaStats.filter((point) => point.y === maxCredits);
    const normalPeople = gpaStats.filter(
      (point) => point.x !== maxGpa && point.y !== maxCredits
    );

    // 同じ場所に重なる赤点を1つにまとめて、件数を数える
    const grouped = new Map();
    for (const point of normalPeople) {
      const key = `${point.x},${point.y}`;
      if (!grouped.has(key)) {
        grouped.set(key, { x: point.x, y: point.y, labels: [], count: 0 });
      }
      grouped.get(key).labels.push(point.label);
      grouped.get(key).count += 1;
    }
    const normalPoints = [...grouped.values()];

    // 赤点の中に重なった件数を書く
    const countPlugin = {
      id: 'countPlugin',
      afterDatasetsDraw(chart) {
        const meta = chart.getDatasetMeta(0);
        const ctx = chart.ctx;
        ctx.save();
        ctx.fillStyle = '#ffffff';
        ctx.font = 'bold 11px sans-serif';
        ctx.textAlign = 'center';
        ctx.textBaseline = 'middle';
        meta.data.forEach((element, index) => {
          const point = normalPoints[index];
          if (point && point.count > 1) {
            ctx.fillText(String(point.count), element.x, element.y);
          }
        });
        ctx.restore();
      }
    };

    // 自分のハートを一番手前に描き直す
    const heartFrontPlugin = {
      id: 'heartFrontPlugin',
      afterDatasetsDraw(chart) {
        const meta = chart.getDatasetMeta(3);
        const ctx = chart.ctx;
        meta.data.forEach((element) => {
          ctx.drawImage(heartImage, element.x - 9, element.y - 9, 18, 18);
        });
      }
    };

    const gpaChart = new Chart(document.getElementById('gpaChart'), {
      type: 'scatter',
      data: {
        datasets: [
          {
            label: 'ユーザー',
            data: normalPoints,
            pointStyle: 'circle',
            pointRadius: normalPoints.map((point) => point.count > 1 ? 11 : 6),
            backgroundColor: '#e53935',
            borderColor: '#b71c1c',
            borderWidth: 1,
            order: 3
          },
          {
            label: 'GPAが一番高い人',
            data: starPoints,
            pointStyle: makeStarImage(),
            pointRadius: 8,
            order: 2
          },
          {
            label: '単位数が一番多い人',
            data: trianglePoints,
            pointStyle: makeTriangleImage(),
            pointRadius: 8,
            order: 2
          },
          {
            label: '自分',
            data: [],
            pointStyle: heartImage,
            pointRadius: 9,
            order: 1
          }
        ]
      },
      options: {
        scales: {
          x: {
            title: { display: true, text: 'GPA' },
            min: 0,
            max: 4
          },
          y: {
            title: { display: true, text: '取得単位数' },
            min: 0,
            max: yMax,
            ticks: {
              stepSize: 10,
              precision: 0,
              callback: (value) => Number.isInteger(value) ? value : ''
            }
          }
        },
        plugins: {
          tooltip: {
            callbacks: {
              label: (context) => {
                const point = context.raw;
                if (point.labels) {
                  return `${point.labels.join('、')}: GPA ${point.x}, ${point.y}単位`;
                }
                return `${point.label}: GPA ${point.x}, ${point.y}単位`;
              }
            }
          }
        }
      },
      plugins: [countPlugin, heartFrontPlugin]
    });

    // 自分のGPAと単位数を入力したら、ハートをその場所に表示する
    const myGpaInput = document.getElementById('myGpa');
    const myCreditsInput = document.getElementById('myCredits');

    function updateMyHeart() {
      const gpa = parseFloat(myGpaInput.value);
      const credits = parseFloat(myCreditsInput.value);
      if (Number.isNaN(gpa) || Number.isNaN(credits)) {
        gpaChart.data.datasets[3].data = [];
      } else {
        gpaChart.data.datasets[3].data = [
          { x: gpa, y: credits, label: '自分' }
        ];
        // 自分の単位数が縦軸の上限を超えたら、上限を伸ばす
        gpaChart.options.scales.y.max = Math.max(
          yMax,
          Math.ceil((credits + 1) / 10) * 10
        );
      }
      gpaChart.update();
    }

    myGpaInput.addEventListener('input', updateMyHeart);
    myCreditsInput.addEventListener('input', updateMyHeart);
    </script>
</body>
</html>