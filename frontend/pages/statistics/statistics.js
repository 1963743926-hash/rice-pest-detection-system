// pages/statistics/statistics.js
const app = getApp();

Page({
  data: {
    statistics: {
      prediction: { total_predictions: 0, today_predictions: 0 },
      training: { successful_trainings: 0, avg_accuracy: 0 }
    },
    chartUrls: { distribution: '', trend: '' }
  },

  onShow() { this.loadStatistics(); },

  async loadStatistics() {
    const baseUrl = app.globalData.apiBaseUrl;
    try {
      const statsRes = await new Promise((resolve, reject) => {
        wx.request({
          url: `${baseUrl}/visualization/statistics`,
          method: 'GET',
          success: (res) => resolve(res),
          fail: (err) => reject(err)
        });
      });
      if (statsRes.data && statsRes.data.success) {
        const stats = statsRes.data.data;
        stats.training.avg_accuracy_percent = (stats.training.avg_accuracy * 100).toFixed(0) + '%';
        this.setData({ statistics: stats });
      }
      this.setData({ 'chartUrls.distribution': `${baseUrl}/visualization/chart/prediction`, 'chartUrls.trend': `${baseUrl}/visualization/chart/trend` });
    } catch (e) { console.error(e); }
  }
});
