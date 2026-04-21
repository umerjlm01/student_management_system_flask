document.addEventListener("DOMContentLoaded", function () {

    /* ----------------------------
       Chart 1: Students by Department
    ----------------------------- */
    if (typeof chartData !== 'undefined') {
        const ctx1 = document.getElementById('myChart');
        if (ctx1) {
            new Chart(ctx1, {
                type: 'bar',
                data: {
                    labels: chartData.labels,
                    datasets: [{
                        label: 'Number of Students',
                        data: chartData.values,
                        backgroundColor: [
                            'rgba(255, 99, 132, 0.5)',
                            'rgba(54, 162, 235, 0.5)',
                            'rgba(255, 206, 86, 0.5)',
                            'rgba(75, 192, 192, 0.5)',
                            'rgba(153, 102, 255, 0.5)',
                            'rgba(255, 159, 64, 0.5)'
                        ],
                        borderColor: [
                            'rgba(255, 99, 132, 1)',
                            'rgba(54, 162, 235, 1)',
                            'rgba(255, 206, 86, 1)',
                            'rgba(75, 192, 192, 1)',
                            'rgba(153, 102, 255, 1)',
                            'rgba(255, 159, 64, 1)'
                        ],
                        borderWidth: 1
                    }]
                },
                options: {
                    responsive: true,
                    scales: { y: { beginAtZero: true } }
                }
            });
        }
    }


    /* ----------------------------
       Chart 3: Single Department Pie Chart (with Percentages)
    ----------------------------- */
    if (typeof singleDeptChartData !== 'undefined') {
        const ctx3 = document.getElementById('singleDeptChart');
        if (ctx3) {
            const total = singleDeptChartData.data.reduce((a, b) => a + b, 0);

            new Chart(ctx3, {
                type: 'pie',
                data: {
                    labels: singleDeptChartData.labels,
                    datasets: [{
                        label: 'Grade Distribution',
                        data: singleDeptChartData.data,
                        backgroundColor: singleDeptChartData.colors,
                        borderColor: '#fff',
                        borderWidth: 1
                    }]
                },
                options: {
                    responsive: true,
                    plugins: {
                        legend: { position: 'bottom' },
                        title: {
                            display: true,
                            text: `Grade Distribution (%) - ${singleDeptChartData.department}`
                        },
                        datalabels: {
                            color: '#fff',
                            font: { weight: 'bold', size: 14 },
                            formatter: (value) => {
                                const percentage = total ? (value / total * 100).toFixed(1) + '%' : '0%';
                                return percentage;
                            }
                        }
                    }
                },
                plugins: [ChartDataLabels]
            });
        }
    }

});
